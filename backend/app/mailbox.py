"""Reads mail from Gmail over IMAP with an app password, and sends mail through Gmail SMTP with the same one.

Fetching is read-only: the inbox is opened with EXAMINE and bodies are fetched with BODY.PEEK, so a fetch marks nothing as
read, moves or deletes nothing. Changes made on the mail page (已读, 归档, 删除, company labels) are written by gmail_sync.py
through the functions at the end of this module. Mails already stored are recognised by their Message-ID and not downloaded
again.

A fetch is either the first one (the whole inbox) or incremental: IMAP gives every mail of a mailbox a rising UID, so
"what came after the last fetch" is "the UIDs above the highest one seen then" (valid while UIDVALIDITY stays the same).
"""
import base64
import email
import imaplib
import json
import re
import smtplib
import ssl
from email import policy
from email.headerregistry import Address
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, parseaddr, parsedate_to_datetime
from html.parser import HTMLParser

HOST = "imap.gmail.com"
SMTP_HOST = "smtp.gmail.com"
TIMEOUT = 30
MAX_BODY = 20000          # characters of text kept per mail
MAX_SIZE = 8 * 1024 * 1024  # a mail bigger than this (attachments) is stored with its headers only
HEADER_BATCH = 200
BODY_BATCH = 10
UID_RE = re.compile(rb"UID (\d+)")
SIZE_RE = re.compile(rb"RFC822\.SIZE (\d+)")
GM_ID_RE = re.compile(rb"X-GM-MSGID (\d+)")
FLAGS_RE = re.compile(rb"FLAGS \(([^)]*)\)")


def gm_id_of(meta: bytes) -> str:
    m = GM_ID_RE.search(meta or b"")
    return m.group(1).decode() if m else ""


def seen_of(meta: bytes) -> bool:
    m = FLAGS_RE.search(meta or b"")
    return bool(m and b"\\Seen" in m.group(1))


class MailError(Exception):
    """A failure with a code the page can translate (errors.* in the frontend messages)."""

    def __init__(self, code: str, params: dict | None = None):
        super().__init__(code)
        self.code = code
        self.params = params or {}


def connect(address: str, password: str) -> imaplib.IMAP4_SSL:
    try:
        imap = imaplib.IMAP4_SSL(HOST, timeout=TIMEOUT, ssl_context=ssl.create_default_context())
    except (OSError, imaplib.IMAP4.error) as e:
        raise MailError("errors.mail_connect_failed", {"error": str(e)}) from e
    try:
        imap.login(address, password.replace(" ", ""))  # Google shows app passwords in four groups
    except imaplib.IMAP4.error as e:
        raise MailError("errors.mail_login_failed") from e
    except OSError as e:
        raise MailError("errors.mail_connect_failed", {"error": str(e)}) from e
    return imap


def send_mail(address: str, password: str, to: str, subject: str, body: str, in_reply_to: str = "", *, cc: str = "",
              bcc: str = "", attachments: list[tuple[str, str, bytes]] = (), references: str = "", html: str = "",
              from_name: str = "") -> str:
    """Sends a mail from the Gmail account (Gmail keeps a copy under Sent), as Gmail's web client does: the text, and with
    html the same as HTML (multipart/alternative). in_reply_to = the Message-ID of the mail that is answered and references
    the whole chain (mail_reply.references), so every mail program threads the reply. to / cc / bcc are address lists as
    written ('Name <a@b>, c@d'); Bcc goes to its receivers but not into the headers. attachments = (file name, MIME type,
    content). from_name = the name shown with the address. Returns the Message-ID of the new mail."""
    msg = EmailMessage()
    try:
        msg["From"] = str(Address(display_name=from_name, addr_spec=address)) if from_name else address
    except (ValueError, IndexError):
        msg["From"] = address
    if to:
        msg["To"] = to
    if cc:
        msg["Cc"] = cc
    if bcc:
        msg["Bcc"] = bcc  # send_message delivers to it and leaves it out of the mail that goes out
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=address.rpartition("@")[2] or None)
    if in_reply_to:
        msg["In-Reply-To"] = in_reply_to if in_reply_to.startswith("<") else f"<{in_reply_to}>"
        msg["References"] = references or msg["In-Reply-To"]
    msg.set_content(body)
    if html:
        msg.add_alternative(html, subtype="html")
    for name, mime, data in attachments:
        maintype, _, subtype = (mime if "/" in mime else "application/octet-stream").partition("/")
        msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=name)
    try:
        with smtplib.SMTP_SSL(SMTP_HOST, 465, timeout=TIMEOUT, context=ssl.create_default_context()) as smtp:
            try:
                smtp.login(address, password.replace(" ", ""))
            except smtplib.SMTPServerDisconnected as e:
                # Gmail answers a wrong password with 535 and then drops the connection, so smtplib's retry with the next
                # AUTH method ends in a disconnect that hides the real cause
                raise MailError("errors.mail_login_failed") from e
            smtp.send_message(msg)
    except smtplib.SMTPAuthenticationError as e:
        raise MailError("errors.mail_login_failed") from e
    except (smtplib.SMTPException, OSError) as e:
        raise MailError("reply.mail_send_failed", {"error": str(e)}) from e
    return msg["Message-ID"]


def chunks(items: list, size: int):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def fetch_items(imap, uids: list[bytes], what: str):
    """UID FETCH -> (meta, literal) pairs. A server may put some items (RFC822.SIZE) after the literal,
    in the bytes imaplib yields behind each pair, so those are appended to meta."""
    typ, data = imap.uid("FETCH", b",".join(uids).decode(), what)
    if typ != "OK":
        raise MailError("errors.mail_fetch_failed", {"error": str(data)})
    return [
        (item[0] + b" " + (data[i + 1] if i + 1 < len(data) and isinstance(data[i + 1], bytes) else b""), item[1])
        for i, item in enumerate(data) if isinstance(item, tuple)
    ]


def open_inbox(imap) -> str:
    """Opens the inbox read-only (EXAMINE); returns its UIDVALIDITY, which says whether saved UIDs still mean anything."""
    typ, data = imap.select("INBOX", readonly=True)
    if typ != "OK":
        raise MailError("errors.mail_fetch_failed", {"error": str(data)})
    _, found = imap.response("UIDVALIDITY")
    return found[0].decode() if found and found[0] else ""


def fetch_new(imap, after_uid: int | None, known: set[str], on_save, on_progress=None, cancelled=lambda: False,
              on_scan=None) -> int | None:
    """Stores (via on_save) the mails of the opened inbox whose Message-ID is not in known, newest first.

    after_uid = None reads the whole inbox, otherwise only the mails with a higher UID. on_save gets each batch of
    parsed mails; on_scan(done, total) reports the Message-ID pass. Returns the highest UID of the inbox, the point
    the next incremental fetch starts from, or None when cancelled."""
    if after_uid is None:
        typ, data = imap.uid("SEARCH", "ALL")
    else:
        typ, data = imap.uid("SEARCH", "UID", f"{after_uid + 1}:*")
    if typ != "OK":
        raise MailError("errors.mail_fetch_failed", {"error": str(data)})
    # "n:*" always includes the newest mail, even when it is older than n
    uids = [u for u in data[0].split() if after_uid is None or int(u) > after_uid]
    top = max((int(u) for u in uids), default=after_uid or 0)

    # Message-IDs and sizes first: a mail that is already stored costs a few bytes instead of a download. Gmail's own id
    # of the mail and whether it is read come along (gmail_sync.py keeps both sides in step with them)
    pending: list[tuple[bytes, str, int, str, bool]] = []
    for scanned, batch in enumerate(chunks(uids, HEADER_BATCH)):
        if cancelled():
            return None
        if on_scan:
            on_scan(scanned * HEADER_BATCH, len(uids))
        for meta, raw in fetch_items(imap, batch, "(UID RFC822.SIZE FLAGS X-GM-MSGID BODY.PEEK[HEADER.FIELDS (MESSAGE-ID)])"):
            uid = UID_RE.search(meta).group(1)
            size = SIZE_RE.search(meta)
            mid = message_id(raw) or f"uid-{uid.decode()}@{HOST}"
            if mid not in known:
                pending.append((uid, mid, int(size.group(1)) if size else 0, gm_id_of(meta), seen_of(meta)))
    pending.reverse()  # newest first: a stopped run has at least the latest mails

    done = 0
    for batch in chunks(pending, BODY_BATCH):
        if cancelled():
            return None
        mails = []
        for uid, mid, size, gm_id, seen in batch:
            # an oversized mail is read as headers only: its attachments are not wanted, and neither are 25 MB downloads
            what = "(UID BODY.PEEK[HEADER])" if size > MAX_SIZE else "(UID BODY.PEEK[])"
            for meta, raw in fetch_items(imap, [uid], what):
                mails.append({**parse_mail(raw, mid), "uid": int(uid), "gm_id": gm_id or None, "seen": seen})
        on_save(mails)
        done += len(batch)
        if on_progress:
            on_progress(done, len(pending))
    return top


def scan_reply_headers(imap, wanted: set[str], on_scan=None, cancelled=lambda: False) -> dict[str, dict] | None:
    """reply_headers of the mails of the opened mailbox whose Message-ID is in wanted (headers only, a few hundred bytes a
    mail): for the mails stored before those headers were kept. None when cancelled."""
    typ, data = imap.uid("SEARCH", "ALL")
    if typ != "OK":
        raise MailError("errors.mail_fetch_failed", {"error": str(data)})
    uids = data[0].split()
    found: dict[str, dict] = {}
    for done, batch in enumerate(chunks(uids, HEADER_BATCH)):
        if cancelled():
            return None
        if on_scan:
            on_scan(done * HEADER_BATCH, len(uids))
        for meta, raw in fetch_items(imap, batch, f"(UID X-GM-MSGID BODY.PEEK[HEADER.FIELDS {REPLY_FIELDS}])"):
            msg = email.message_from_bytes(raw, policy=policy.default)
            if (mid := header_text(msg, "message-id")) in wanted:
                found[mid] = {**reply_headers(msg), "gm_id": gm_id_of(meta) or None}
    return found


def inbox_state(imap) -> dict[str, bool]:
    """Every mail of the opened inbox: Gmail's id of it -> whether it is read. What is not in it was archived (or deleted)."""
    typ, data = imap.uid("SEARCH", "ALL")
    if typ != "OK":
        raise MailError("errors.mail_fetch_failed", {"error": str(data)})
    state: dict[str, bool] = {}
    for batch in chunks(data[0].split(), 1000):
        typ, items = imap.uid("FETCH", b",".join(batch).decode(), "(UID FLAGS X-GM-MSGID)")
        if typ != "OK":
            raise MailError("errors.mail_fetch_failed", {"error": str(items)})
        for item in items:
            meta = item[0] if isinstance(item, tuple) else item
            if isinstance(meta, bytes) and (gm := gm_id_of(meta)):
                state[gm] = seen_of(meta)
    return state


ALL_FLAG = re.compile(rb"\(([^)]*)\)\s+\S+\s+(.+)$")


def special_box(imap, flag: bytes) -> str | None:
    """Name of one of Gmail's own folders by its flag (b"\\Sent", b"\\Trash", b"\\All"), as LIST gives it (quoted); the names
    depend on the account's language."""
    typ, data = imap.list()
    for line in data if typ == "OK" else []:
        m = ALL_FLAG.match(line or b"")
        if m and flag in m.group(1).split():
            return m.group(2).decode()
    return None


def open_box(imap, name: str) -> str:
    """Opens a folder read-only; returns its UIDVALIDITY (see open_inbox)."""
    typ, data = imap.select(name, readonly=True)
    if typ != "OK":
        raise MailError("errors.mail_fetch_failed", {"error": str(data)})
    _, found = imap.response("UIDVALIDITY")
    return found[0].decode() if found and found[0] else ""


def open_all_mail(imap, readonly: bool = True) -> None:
    """Opens Gmail's 所有邮件 (every mail, archived and sent ones too); its name depends on the account's language, the \\All
    flag tells which it is. Falls back to the inbox. readonly False to change mails (gmail_sync.py)."""
    typ, data = imap.list()
    for line in data if typ == "OK" else []:
        m = ALL_FLAG.match(line or b"")
        if m and b"\\All" in m.group(1):
            if imap.select(m.group(2).decode(), readonly=readonly)[0] == "OK":
                return
    if imap.select("INBOX", readonly=readonly)[0] != "OK":
        raise MailError("errors.mail_fetch_failed", {"error": "select"})


# ---------- changing mails in Gmail (gmail_sync.py); 所有邮件 opened with readonly False ----------

def find_gm(imap, gm_id: str) -> bytes | None:
    """UID of the mail with Gmail's id gm_id in the opened mailbox, or None."""
    typ, data = imap.uid("SEARCH", "X-GM-MSGID", gm_id)
    uids = data[0].split() if typ == "OK" and data and data[0] else []
    return uids[-1] if uids else None


def gm_id_by_uid(imap, uid: bytes) -> str:
    typ, data = imap.uid("FETCH", uid.decode(), "(UID X-GM-MSGID)")
    for item in data if typ == "OK" else []:
        meta = item[0] if isinstance(item, tuple) else item
        if isinstance(meta, bytes) and (gm := gm_id_of(meta)):
            return gm
    return ""


def store(imap, uids: list[bytes], what: str, value: str) -> None:
    """UID STORE on mails: what = '+FLAGS' / '-FLAGS' / '+X-GM-LABELS' / '-X-GM-LABELS', value = '(\\Seen)' etc."""
    if not uids:
        return
    typ, data = imap.uid("STORE", b",".join(uids).decode(), what, value)
    if typ != "OK":
        raise MailError("errors.gmail_sync_failed", {"error": str(data)})


def mutf7(name: str) -> str:
    """A label / mailbox name in IMAP's modified UTF-7 (RFC 3501 5.1.3): 'OfferManager/株式会社' -> 'OfferManager/&aqpfD4ow-'."""
    out, run = [], []

    def flush():
        if run:
            raw = "".join(run).encode("utf-16-be")
            out.append("&" + base64.b64encode(raw).decode().rstrip("=").replace("/", ",") + "-")
            run.clear()

    for ch in name:
        if 0x20 <= ord(ch) <= 0x7E:
            flush()
            out.append("&-" if ch == "&" else ch)
        else:
            run.append(ch)
    flush()
    return "".join(out)


def from_mutf7(name: str) -> str:
    """The other way round: 'OfferManager/&aqpfD4ow-' -> 'OfferManager/株式会社'."""
    def run(m: re.Match) -> str:
        if not m.group(1):
            return "&"
        raw = m.group(1).replace(",", "/")
        return base64.b64decode(raw + "=" * (-len(raw) % 4)).decode("utf-16-be")

    return re.sub(r"&([^-]*)-", run, name)


def quoted(name: str) -> str:
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'


def unquoted(name: str) -> str:
    """A mailbox name as LIST gives it ('"OfferManager/&aqpfD4ow-"') without the quotes."""
    if len(name) >= 2 and name[0] == name[-1] == '"':
        return re.sub(r'\\(.)', r"\1", name[1:-1])
    return name


def ensure_label(imap, name: str) -> str:
    """Creates the Gmail label name when it is not there (Gmail labels are mailboxes); returns it as X-GM-LABELS takes it."""
    encoded = quoted(mutf7(name))
    try:
        imap.create(encoded)  # 'already exists' is answered NO: nothing to do then
    except imaplib.IMAP4.error:
        pass
    return encoded


def find_message(imap, mid: str) -> bytes | None:
    """UID of the mail with this Message-ID in the opened mailbox (Gmail's own search, rfc822msgid:), or None."""
    typ, data = imap.uid("SEARCH", "X-GM-RAW", '"rfc822msgid:' + mid.strip("<> ").replace('"', "") + '"')
    uids = data[0].split() if typ == "OK" and data and data[0] else []
    return uids[-1] if uids else None


def read_reply_headers(imap, uid: bytes) -> dict:
    for _, raw in fetch_items(imap, [uid], f"(UID BODY.PEEK[HEADER.FIELDS {REPLY_FIELDS}])"):
        return reply_headers(email.message_from_bytes(raw, policy=policy.default))
    return {}


def read_attachments(imap, uid: bytes) -> list[tuple[str, str, bytes]]:
    """The files attached to a mail as (file name, MIME type, content), in the order of attachment_list."""
    out = []
    for _, raw in fetch_items(imap, [uid], "(UID BODY.PEEK[])"):
        msg = email.message_from_bytes(raw, policy=policy.default)
        for part in msg.iter_attachments():
            out.append((part.get_filename() or "", part.get_content_type(), part.get_payload(decode=True) or b""))
    return out


def message_id(raw: bytes) -> str:
    msg = email.message_from_bytes(raw, policy=policy.default)
    return header_text(msg, "message-id")


def header_text(msg, name: str) -> str:
    try:
        return str(msg[name] or "").strip()
    except Exception:  # noqa: BLE001  a malformed header must not lose the whole mail
        return str(msg.get(name, "") or "").strip()


def sent_at(msg) -> str | None:
    """The Date header as local time without a zone, like every other timestamp in the database."""
    try:
        dt = parsedate_to_datetime(header_text(msg, "date"))
    except (TypeError, ValueError):
        return None
    if dt.tzinfo is not None:
        dt = dt.astimezone()
    return dt.replace(tzinfo=None).isoformat(timespec="seconds")


def parse_mail(raw: bytes, mid: str) -> dict:
    msg = email.message_from_bytes(raw, policy=policy.default)
    name, addr = parseaddr(header_text(msg, "from"))
    return {
        "message_id": mid,
        "sender_name": name.strip(),
        "sender_addr": addr.strip().lower(),
        **reply_headers(msg),
        "subject": re.sub(r"\s+", " ", header_text(msg, "subject")),
        "body": body_text(msg),
        "attachments": attachment_list(msg),
        "sent_at": sent_at(msg),
    }


REPLY_FIELDS = "(MESSAGE-ID REPLY-TO REFERENCES IN-REPLY-TO TO CC)"  # what a reply needs of a mail (reply_headers)


def reply_headers(msg) -> dict:
    """What answering a mail needs of it: who gets the answer (Reply-To, else From), everyone it went to (reply to all) and
    the thread it is in (References, else In-Reply-To)."""
    def one_line(name: str) -> str:
        return re.sub(r"\s+", " ", header_text(msg, name))

    return {"reply_to": one_line("reply-to"), "refs": one_line("references") or one_line("in-reply-to"),
            "to_addr": one_line("to"), "cc_addr": one_line("cc")}


def attachment_list(msg) -> str:
    """JSON [{name, size}] of the files attached to a mail ('' = none). Only the names are kept, not the files."""
    found = []
    try:
        for part in msg.iter_attachments():
            payload = part.get_payload(decode=True) or b""
            found.append({"name": part.get_filename() or "", "size": len(payload)})
    except Exception:  # noqa: BLE001  a malformed part must not lose the whole mail
        pass
    return json.dumps(found, ensure_ascii=False) if found else ""


def part_text(part) -> str:
    try:
        return part.get_content()
    except (LookupError, UnicodeDecodeError, AssertionError):  # an unknown charset: decode it as best as we can
        payload = part.get_payload(decode=True) or b""
        return payload.decode("utf-8", "replace")


def body_text(msg) -> str:
    """Plain text of a mail: its text/plain part, or its HTML part reduced to text. Attachments are ignored."""
    text = ""
    for kind in ("plain", "html"):
        part = msg.get_body(preferencelist=(kind,))
        if part is None:
            continue
        text = part_text(part)
        if kind == "html":
            text = html_to_text(text)
        if text.strip():
            break
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text[:MAX_BODY]


class _Text(HTMLParser):
    BLOCKS = {"br", "p", "div", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6", "table", "blockquote"}
    SKIP = {"script", "style", "title"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip = 0
        self.hrefs: list[str] = []  # open <a> tags: the link target, or '' when it is not a web link

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag in self.BLOCKS:
            self.out.append("\n")
        elif tag == "a":
            href = dict(attrs).get("href") or ""
            self.hrefs.append(href if href.startswith(("http://", "https://")) else "")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCKS:
            self.out.append("\n")
        elif tag == "a" and self.hrefs:
            href = self.hrefs.pop()
            if href and href not in "".join(self.out[-3:]):  # a link written as "こちら" would otherwise lose its address
                self.out.append(f" ({href})")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_to_text(html: str) -> str:
    parser = _Text()
    parser.feed(html)
    parser.close()
    return re.sub(r"[ \t]+", " ", "".join(parser.out))
