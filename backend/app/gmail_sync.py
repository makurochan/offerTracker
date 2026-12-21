"""与 Gmail 同步: the mail page and Gmail act as one mailbox.

- 已读 / 未读 and 归档 (out of the inbox) go both ways. Each mail keeps the state both sides had at the last sync
  (gm_seen, gm_inbox; NULL = not known yet). At a fetch, Gmail's state is taken over for every mail not changed here since
  (pull); a mail changed here differs from that state, and the worker writes it to Gmail and records the new one (push).
- A mail in a company gets the Gmail label '<company>' (setting gmail_labels): moved along when the mail goes to another
  company or the company is renamed, taken off when it leaves the company. The labels used to sit under 'OfferManager/';
  flatten_labels moves those once.
- 删除 here moves the mail to the Gmail trash (the gmail_trash queue) and removes it here.

The worker runs in the background, kicked after every change here and looking again every few minutes (a change made while
Gmail could not be reached goes out later). Turning gmail_sync off stops both directions; the mails stay as they are.
"""
import imaplib
import json
import re
import sqlite3
import threading
import traceback

from .database import connect, get_settings, now_iso, save_settings
from .mail_reply import real_id
from .mailbox import (ALL_FLAG, MailError, ensure_label, find_gm, find_message, from_mutf7, gm_id_by_uid, mutf7, open_all_mail,
                      quoted, store, unquoted)
from .mailbox import connect as imap_connect
from .sync.base import get_login

LEGACY_ROOT = "OfferManager"  # the parent label the company labels used to sit under
LABELS_FLAT = "gmail_labels_flat"  # settings key: set once the labels under LEGACY_ROOT were moved (flatten_labels)
SYNC_ERROR = "gmail_sync_error"  # settings key: why the last push failed ({code, params, at}); removed once one goes through
RETRY = 60  # seconds before a failed push is tried again
IDLE = 300  # seconds between looks when nothing was kicked
_kick = threading.Event()
_stop = threading.Event()
_thread: threading.Thread | None = None


def label_of(company: str | None) -> str:
    """The Gmail label of a company; a '/' in its name would nest labels, so it becomes a full-width one."""
    name = re.sub(r"[/\\]", "／", (company or "").strip())
    return name


def active(db: sqlite3.Connection) -> bool:
    login = get_login(db, "gmail")
    return bool(get_settings(db)["gmail_sync"] and login.get("email") and login.get("password"))


def before_change(db: sqlite3.Connection, where: str, params=()) -> None:
    """Call before unread / archived of mails change here: a mail whose synced state is not known yet takes the one it has
    now, so the change counts as made here and goes to Gmail."""
    db.execute(f"UPDATE emails SET gm_seen = COALESCE(gm_seen, 1 - unread), gm_inbox = COALESCE(gm_inbox, 1 - archived)"
               f" WHERE {where}", params)


def pull(db: sqlite3.Connection, inbox: dict[str, bool]) -> int:
    """At a fetch: takes over 已读 and 归档 as Gmail has them (inbox = Gmail id -> read, of every mail in the Gmail inbox)
    for each mail not changed here since the last sync. Returns how many mails changed. The caller commits."""
    changed = []
    for r in db.execute("SELECT id, gm_id, unread, archived, gm_seen, gm_inbox FROM emails WHERE gm_id IS NOT NULL AND sent = 0"):
        in_inbox = int(r["gm_id"] in inbox)
        archived, gm_inbox = r["archived"], r["gm_inbox"]
        if gm_inbox is None or 1 - archived == gm_inbox:  # not changed here: Gmail's state holds
            archived, gm_inbox = 1 - in_inbox, in_inbox
        unread, gm_seen = r["unread"], r["gm_seen"]
        if r["gm_id"] in inbox and (gm_seen is None or 1 - unread == gm_seen):  # read state is known for inbox mails only
            seen = int(inbox[r["gm_id"]])
            unread, gm_seen = 1 - seen, seen
        if (archived, gm_inbox, unread, gm_seen) != (r["archived"], r["gm_inbox"], r["unread"], r["gm_seen"]):
            changed.append((archived, gm_inbox, unread, gm_seen, r["id"]))
    db.executemany("UPDATE emails SET archived = ?, gm_inbox = ?, unread = ?, gm_seen = ? WHERE id = ?", changed)
    return len(changed)


def pending(db: sqlite3.Connection, labels: bool) -> list[dict]:
    """The mails whose state here differs from what Gmail has: each with what is to be done."""
    out = []
    for r in db.execute("SELECT e.id, e.message_id, e.gm_id, e.sent, e.unread, e.archived, e.gm_seen, e.gm_inbox, e.gm_label,"
                        " o.company FROM emails e LEFT JOIN offers o ON o.id = e.offer_id"):
        want = label_of(r["company"]) if labels else r["gm_label"]  # labels off: what is there stays
        seen = None if r["sent"] or r["gm_seen"] is None or 1 - r["unread"] == r["gm_seen"] else 1 - r["unread"]
        inbox = None if r["sent"] or r["gm_inbox"] is None or 1 - r["archived"] == r["gm_inbox"] else 1 - r["archived"]
        if seen is not None or inbox is not None or want != r["gm_label"]:
            out.append({**dict(r), "seen": seen, "inbox": inbox, "want": want})
    return out


def locate(db: sqlite3.Connection, imap, gm_id: str | None, message_id: str) -> bytes | None:
    """UID of a mail in 所有邮件: by Gmail's id, else by its Message-ID (whose Gmail id is then kept)."""
    if gm_id and (uid := find_gm(imap, gm_id)):
        return uid
    mid = real_id(message_id)
    uid = find_message(imap, mid) if mid else None
    if uid and not gm_id and (gm := gm_id_by_uid(imap, uid)):
        db.execute("UPDATE emails SET gm_id = ? WHERE message_id = ?", (gm, message_id))
    return uid


def trash_box(imap) -> str:
    """Gmail's 垃圾箱 (its name depends on the account's language; the \\Trash flag tells which it is)."""
    typ, data = imap.list()
    for line in data if typ == "OK" else []:
        m = ALL_FLAG.match(line or b"")
        if m and b"\\Trash" in m.group(1):
            return m.group(2).decode()
    return '"[Gmail]/Trash"'


def push(db: sqlite3.Connection, imap, work: list[dict]) -> None:
    for r in work:
        uid = locate(db, imap, r["gm_id"], r["message_id"])
        if uid is not None:
            if r["seen"] is not None:
                store(imap, [uid], "+FLAGS" if r["seen"] else "-FLAGS", "(\\Seen)")
            if r["inbox"] is not None:
                store(imap, [uid], "+X-GM-LABELS" if r["inbox"] else "-X-GM-LABELS", "(\\Inbox)")
            if r["want"] != r["gm_label"]:
                if r["gm_label"]:
                    store(imap, [uid], "-X-GM-LABELS", f"({quoted(mutf7(r['gm_label']))})")
                if r["want"]:
                    store(imap, [uid], "+X-GM-LABELS", f"({ensure_label(imap, r['want'])})")
        # done (or Gmail no longer has the mail: nothing to do there): both sides agree now
        db.execute("UPDATE emails SET gm_seen = CASE WHEN gm_seen IS NULL THEN NULL ELSE ? END,"
                   " gm_inbox = CASE WHEN gm_inbox IS NULL THEN NULL ELSE ? END, gm_label = ? WHERE id = ?",
                   (1 - r["unread"], 1 - r["archived"], r["want"], r["id"]))
        db.commit()  # each mail is kept as done even if a later one fails


def flatten_labels(db: sqlite3.Connection, imap) -> None:
    """Renames each label 'OfferManager/<company>' in Gmail to '<company>' (when that one is there already, its mails get it
    and the old one goes), then the empty 'OfferManager'; the labels kept here follow. Done once (LABELS_FLAT)."""
    typ, data = imap.list('""', quoted(LEGACY_ROOT + "/*"))
    left = False
    for line in data if typ == "OK" else []:
        m = ALL_FLAG.match(line) if isinstance(line, bytes) else None
        if not m:
            continue
        old = quoted(unquoted(m.group(2).decode()))
        name = from_mutf7(unquoted(m.group(2).decode()))[len(LEGACY_ROOT) + 1:]
        try:
            if not name or imap.rename(old, quoted(mutf7(name)))[0] == "OK":
                continue
            if imap.select(old)[0] == "OK":
                typ, found = imap.uid("SEARCH", "ALL")
                store(imap, found[0].split() if typ == "OK" and found and found[0] else [], "+X-GM-LABELS",
                      f"({ensure_label(imap, name)})")
                imap.unselect()
            left = left or imap.delete(old)[0] != "OK"
        except imaplib.IMAP4.error:
            left = True
    if not left:
        try:
            imap.delete(quoted(LEGACY_ROOT))  # 'no such label' is answered NO: nothing to do then
        except imaplib.IMAP4.error:
            pass
    db.execute("UPDATE emails SET gm_label = substr(gm_label, ?) WHERE gm_label LIKE ?",
               (len(LEGACY_ROOT) + 2, LEGACY_ROOT + "/%"))
    if not left:
        save_settings(db, {LABELS_FLAT: True})
    db.commit()


def empty_trash_queue(db: sqlite3.Connection, imap) -> None:
    rows = db.execute("SELECT message_id, gm_id FROM gmail_trash").fetchall()
    if not rows:
        return
    box = trash_box(imap)
    for r in rows:
        if (uid := locate(db, imap, r["gm_id"], r["message_id"])) is not None:
            typ, data = imap.uid("MOVE", uid.decode(), box)
            if typ != "OK":
                raise MailError("errors.gmail_sync_failed", {"error": str(data)})
        db.execute("DELETE FROM gmail_trash WHERE message_id = ?", (r["message_id"],))
        db.commit()


def run_once() -> bool:
    """Writes to Gmail what changed here. Returns True when it should be tried again soon (it failed)."""
    db = connect()
    imap = None
    try:
        if not active(db):
            return False
        labels = get_settings(db)["gmail_labels"]
        flat = db.execute("SELECT 1 FROM settings WHERE key = ?", (LABELS_FLAT,)).fetchone()
        work = pending(db, labels)
        if not work and flat and not db.execute("SELECT 1 FROM gmail_trash LIMIT 1").fetchone():
            return False
        login = get_login(db, "gmail")
        imap = imap_connect(login["email"], login["password"])
        if not flat:
            flatten_labels(db, imap)
            work = pending(db, labels)
        open_all_mail(imap, readonly=False)
        push(db, imap, work)
        empty_trash_queue(db, imap)
        db.execute("DELETE FROM settings WHERE key = ?", (SYNC_ERROR,))
        db.commit()
        return False
    except Exception as e:  # noqa: BLE001  no network, a refused login …: kept, tried again later
        traceback.print_exc()
        code, params = (e.code, e.params) if isinstance(e, MailError) else ("errors.gmail_sync_failed", {"error": str(e)})
        try:
            save_settings(db, {SYNC_ERROR: {"code": code, "params": params, "at": now_iso()}})
            db.commit()
        except sqlite3.Error:
            pass
        return True
    finally:
        db.close()
        if imap is not None:
            try:
                imap.logout()
            except Exception:  # noqa: BLE001
                pass


def last_error(db: sqlite3.Connection) -> dict | None:
    row = db.execute("SELECT value FROM settings WHERE key = ?", (SYNC_ERROR,)).fetchone()
    return json.loads(row["value"]) if row else None


def kick() -> None:
    """Something changed here: the worker writes it to Gmail now."""
    _kick.set()


def _loop() -> None:
    while not _stop.is_set():
        retry = False
        try:
            retry = run_once()
        except Exception:  # noqa: BLE001  a broken round must not end the worker
            traceback.print_exc()
        _kick.wait(RETRY if retry else IDLE)
        _kick.clear()


def start_gmail_sync() -> None:
    global _thread
    if _thread and _thread.is_alive():
        return
    _stop.clear()
    _thread = threading.Thread(target=_loop, name="gmail-sync", daemon=True)
    _thread.start()


def stop_gmail_sync() -> None:
    _stop.set()
    _kick.set()
