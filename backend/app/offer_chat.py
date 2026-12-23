"""询问 AI of the offer detail page: a chat with the AI chosen on the settings page about one company — what to do next,
how to prepare, what to watch out for. Each question goes with everything the app knows of the company (offer_brief):
the offer itself, its status and timeline, its 日程, the AI 分析 of its messages and mails (to-dos, what the user waits for),
the 公司背调 report, the 募集要項, the company's own messages and mails, its analyzed videos, the user's ES (es_brief: the
base version of each entry sheet, the versions written for this company, the analyzed 其他资料) and the 逆質問 prepared
for it. An offer has any number of conversations (offer_chat_threads, the list on the left of the page,
like a chat app's history); the latest turns of the conversation go along with each question.

A question can carry images and documents (offer_chat_files, stored in IMAGES_DIR): an image goes to the AI as a picture
(a model that reads none, such as DeepSeek, refuses the question), a document as its text. The pictures of earlier
questions go along again while they fit in HISTORY_PIECES, so a follow-up can still be about them.

One question per conversation is answered at a time; the question is saved before the AI is asked, so a page opened
meanwhile shows it as waiting (running). When the AI fails the question is taken back out (and the conversation it
would have begun) and the error goes to the page.
"""
import base64
import binascii
import json
import re
import sqlite3
import threading
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException

from .analyze import get_analysis
from .database import IMAGES_DIR, get_db, get_settings, now_iso
from .doctext import DOC_TYPES, DocTextError, extract
from .i18n import get_lang, output_rule
from .llm import ready, unready_error
from .entry_sheets import _profile
from .media import IMAGE_TYPES, MediaError, _jpegs, es_notes
from .research import SALARY_MARK, ResearchError, _chat, _first_hand, _offer_context, _postings, load_report
from .schedules import NOTE_LANG, WEEKDAYS, offer_schedules
from .schemas import STATUS_LABELS, ChatIn
from .uploads import serve

router = APIRouter(prefix="/api/offers")

HISTORY_MESSAGES = 16  # earlier messages of the chat sent along with a question
FIRST_HAND_CHARS = 24000  # 募集要項 + messages + mails + videos together
REPORT_CHARS = 8000
ES_CHARS = 12000  # the base versions and this company's versions together
ES_NOTES_CHARS = 3000
EVENTS = 20  # latest timeline entries
REPORT_KEYS = ("official_name", "summary", "business", "financials", "reputation", "dispatch", "employment",
               "positives", "risks", "verify_at", "questions_to_ask")
CITATION = re.compile(r"\s*\[\d+\]")
FILES_MAX_MB = 25  # all the files of one question together
DOC_CHARS = 30000  # of each document of the question asked
HISTORY_DOC_CHARS = 6000  # of each document of an earlier question
QUESTION_PIECES = 20  # pictures sent with the question asked (a long screenshot is cut into several, media._jpegs)
HISTORY_PIECES = 6  # pictures of earlier questions sent again, the latest first

PROMPT = """你是一名熟悉日本求职（新卒・中途）的求职顾问，在帮一名在日本求职的求职者推进公司「{company}」的选考。今天是 {today}（{weekday}）。
求职者可能附上图片（截图、照片）或文件（文件内容以文字附在问题后面），回答时结合它们。
系统消息的最后是这个应用里关于这家公司的全部资料：基本信息、当前状态和时间线、日程、往来消息和邮件的 AI 分析（待办、在等对方的事）、公司背调、募集要项、企业的消息和邮件原文、说明会视频的内容、求职者的 ES（基础版写的是求职者本人的经历、自我PR、学チカ等，还有为这家公司写的版本）和准备好的逆質問。
回答求职者的问题：
- 先根据资料里的具体事实回答（日期、截止、对方的要求、待办、联系方式），给出明确、能马上照着做的建议，按轻重缓急排列。需要回复或联系对方时，说清楚联系谁、用什么方式、什么时候之前、说什么。
- 被问到「接下来该做什么」时：先看已经过期或快到期的待办和日程，再看在等对方回复的事（等太久时建议怎么跟进），再给准备上的建议（ES、面试、逆質問、要确认的条件）。
- 要准备面试回答、自我介绍、志望动机或 ES 文案时，以 ES 里写的经历和事实为依据（有这家公司的版本时优先用它），结合这家公司的资料来组织；不要编造 ES 里没有的经历、数字或资格，资料不够时说清楚需要求职者补充什么。
- 资料里没有的信息直接说没有，不要编造日期、联系人、选考流程或公司情况；可以给一般性的建议，但要说明这是一般情况。
- 简洁，用 Markdown 排版（小标题、列表、**加粗**），不要写来源编号。
- 用{note_lang}回答；公司名、制度名等专有名词保留日文原文；求职者要日语邮件、话术或 ES 文案时，那部分用自然的日语写。
只输出一个 JSON 对象：{{"text": "回答（Markdown）"}}"""

_running: set[int] = set()  # conversations whose question is being answered
_lock = threading.Lock()


def fetch_offer(db: sqlite3.Connection, offer_id: int) -> dict:
    row = db.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "errors.offer_not_found"})
    return dict(row)


def _event_line(r) -> str:
    title = r["title"]
    if r["title_code"]:  # a system event: its code and params say what happened
        title = r["title_code"] + (f" {r['title_params']}" if r["title_params"] else "")
    return f"- {r['happened_at'][:16].replace('T', ' ')} {title}" + (f"：{r['note'][:300]}" if r["note"] else "")


def offer_brief(db: sqlite3.Connection, offer: dict, base_es: bool = True) -> str:
    """Everything the app knows of the company, as prompt text (no login data: the マイページ password stays out).
    base_es False: without the base ES and 其他资料 (the 询问 AI page sends them once for all the companies it names)."""
    oid = offer["id"]
    now = datetime.now().isoformat(timespec="minutes")
    head = [_offer_context(offer), f"当前状态：{STATUS_LABELS.get(offer['status'], offer['status'])}"]
    for key, label in [("received_at", "收到 Offer"), ("deadline", "截止"), ("contact", "联系人")]:
        if offer.get(key):
            head.append(f"{label}：{offer[key]}")
    if offer.get("next_action"):
        head.append(f"求职者记下的下一步：{offer['next_action']}" + (f"（{offer['next_action_at']}）" if offer.get("next_action_at") else ""))
    salary = (offer.get("notes") or "").partition(SALARY_MARK)[2].strip()
    if salary:
        head.append(f"初任給・待遇（同步自求职网站）：{salary[:600]}")
    parts = ["【基本信息】\n" + "\n".join(head)]

    events = db.execute("SELECT * FROM events WHERE offer_id = ? ORDER BY happened_at DESC, id DESC LIMIT ?", (oid, EVENTS)).fetchall()
    if events:
        parts.append("【时间线（新→旧）】\n" + "\n".join(_event_line(r) for r in events))

    schedules = offer_schedules(db, oid)
    if schedules:
        lines = []
        for s in schedules:
            when = s["start_at"][:10] if s["all_day"] else s["start_at"][:16].replace("T", " ")
            state = "已完成" if s["done"] else ("已过去" if (s["end_at"] or s["start_at"]) < now else "未到")
            kind = "截止" if s["due"] else s["type"]
            extra = "".join(f" / {v}" for v in (s["location"], s["url"], (s["note"] or "")[:200]) if v)
            lines.append(f"- [{state}] {when} {kind}：{s['title']}{extra}")
        parts.append("【日程】\n" + "\n".join(lines))

    if analysis := get_analysis(db, oid):
        lines = [f"概要：{analysis['summary']}"] if analysis.get("summary") else []
        for a in analysis.get("actions", []):
            done = "求职者已忽略" if a.get("ignored_at") else "已完成" if a.get("confirmed_at") else "未完成"
            due = f"，期限 {a['due']}" if a.get("due") else ""
            lines.append(f"- 待办[{done}，{a.get('priority', '')}{due}] {a['title']}：{(a.get('detail') or '')[:300]}")
        for w in analysis.get("waiting", []):
            confirmed = ("（求职者已忽略）" if w in (analysis.get("waiting_ignored") or {})
                         else "（已确认）" if w in (analysis.get("waiting_confirmed") or {}) else "")
            lines.append(f"- 在等对方{confirmed}：{w}")
        if lines:
            parts.append(f"【往来消息和邮件的 AI 分析（{analysis.get('created_at', '')[:16]}）】\n" + "\n".join(lines))

    if report := load_report(db, offer["company"]):
        facts = {k: report[k] for k in REPORT_KEYS if report.get(k)}
        if facts:
            parts.append("【公司背调】\n" + CITATION.sub("", json.dumps(facts, ensure_ascii=False))[:REPORT_CHARS])

    if first := _first_hand(db, oid, _postings(db, oid)):
        parts.append(first[:FIRST_HAND_CHARS])

    if es := es_brief(db, oid, base_es):
        parts.append(es)

    questions = db.execute(
        "SELECT question, note, asked FROM interview_questions WHERE offer_id = ? ORDER BY asked, starred DESC, id LIMIT 30", (oid,)
    ).fetchall()
    if questions:  # 要问的事: an asked one goes with its note, where its answer is written down
        parts.append("【要问这家公司的事（逆質問 / 待确认事项）】\n" + "\n".join(
            f"- [已问] {q['question']}" + (f"（备注/回答：{q['note'][:300]}）" if q["note"] else "")
            if q["asked"] else f"- [还没问] {q['question']}"
            for q in questions))
    return "\n\n".join(parts)


def es_brief(db: sqlite3.Connection, offer_id: int | None, base: bool = True) -> str:
    """The user's ES as prompt text: the base version of each entry sheet (what the user writes of themself, private
    fields left out, see _profile), the versions linked to this offer with their content where it differs from the base,
    and what the analyzed 其他资料 of the entry sheet page say. offer_id None: no company's versions; base False: only
    those versions."""
    sheets = db.execute(
        "SELECT s.id, s.title, MIN(v.id) AS base_id FROM entry_sheets s JOIN es_versions v ON v.sheet_id = s.id"
        " GROUP BY s.id ORDER BY s.id").fetchall()
    blocks = []
    for s in sheets:
        of = f"「{s['title']}」" if len(sheets) > 1 else ""
        base_text = _profile(db, s["id"], s["base_id"], 0)
        if base and base_text:
            blocks.append(f"【求职者的 ES{of}·基础版】\n{base_text}")
        for v in db.execute("SELECT id, name, status, deadline FROM es_versions WHERE sheet_id = ? AND offer_id = ? AND id != ?"
                            " ORDER BY id", (s["id"], offer_id, s["base_id"])):
            text = _profile(db, s["id"], v["id"], 0)
            blocks.append(f"【求职者为这家公司写的 ES{of}·版本「{v['name']}」（{v['status']}"
                          + (f"，提出期限 {v['deadline']}" if v["deadline"] else "") + "）】\n"
                          + ("内容与基础版相同" if text == base_text else text or "（还没写内容）"))
    text = "\n\n".join(blocks)
    if len(text) > ES_CHARS:
        text = text[:ES_CHARS] + "\n……（后面省略）"
    if base and (notes := es_notes(db, ES_NOTES_CHARS)):
        text += "\n\n【求职者的其他资料（ES 页面上传的成绩证明、证书、自我介绍视频等，AI 分析的摘要）】\n" + notes
    return text.strip()


def thread_list(db: sqlite3.Connection, offer_id: int) -> list[dict]:
    """The conversations of an offer, the latest first, each with running: a question of it is being answered."""
    with _lock:
        running = set(_running)
    return [{**dict(r), "running": r["id"] in running} for r in db.execute(
        "SELECT t.id, t.title, t.created_at, t.updated_at, COUNT(c.id) AS count FROM offer_chat_threads t"
        " LEFT JOIN offer_chats c ON c.thread_id = t.id WHERE t.offer_id = ? GROUP BY t.id ORDER BY t.updated_at DESC, MAX(c.id) DESC, t.id DESC",
        (offer_id,))]


def chat_ai(db: sqlite3.Connection, payload: ChatIn) -> tuple[str, str]:
    """(provider, model) a question goes to: the AI picked next to the question box, else the one of the settings page
    (a provider picked without a model: the settings page's model of it). One without its key or login is refused."""
    settings = get_settings(db)
    provider = payload.provider or settings["ai_provider"]
    if not ready(provider):
        code, params = unready_error(provider)
        raise HTTPException(400, detail={"code": code, "params": params})
    return provider, payload.model or settings[f"{provider}_model"]


def fetch_thread(db: sqlite3.Connection, offer_id: int, thread_id: int) -> dict:
    row = db.execute("SELECT * FROM offer_chat_threads WHERE id = ? AND offer_id = ?", (thread_id, offer_id)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "errors.chat_not_found"})
    return dict(row)


def files_of(db: sqlite3.Connection, chat_ids: list[int], prefix: str = "offer") -> dict[int, list[dict]]:
    """The files of these messages: chat id -> its files in the order they were sent. prefix "global": of the 询问 AI
    page (global_chat.py), whose tables are named the same way."""
    out: dict[int, list[dict]] = {}
    if chat_ids:
        for r in db.execute(f"SELECT * FROM {prefix}_chat_files WHERE chat_id IN ({','.join('?' * len(chat_ids))}) ORDER BY id", chat_ids):
            out.setdefault(r["chat_id"], []).append(dict(r))
    return out


def remove_files(names) -> None:
    for name in names:
        (IMAGES_DIR / name).unlink(missing_ok=True)


def save_files(attachments) -> list[dict]:
    """Writes the files of a question to IMAGES_DIR and reads a document's text: [{name, mime, size, filename, text}].
    Only images and documents are taken; when one is refused none is kept."""
    out, total = [], 0
    try:
        for a in attachments:
            mime = a.type.split(";")[0].strip().lower()
            ext = IMAGE_TYPES.get(mime) or DOC_TYPES.get(mime)
            if not ext:
                raise HTTPException(415, detail={"code": "errors.chat_file_type", "params": {"name": a.name}})
            try:
                raw = base64.b64decode(a.data, validate=True)
            except (binascii.Error, ValueError):
                raw = b""
            if not raw:
                raise HTTPException(422, detail={"code": "errors.chat_file_bad", "params": {"name": a.name}})
            total += len(raw)
            if total > FILES_MAX_MB * 1024 * 1024:
                raise HTTPException(413, detail={"code": "errors.chat_files_too_large", "params": {"mb": FILES_MAX_MB}})
            IMAGES_DIR.mkdir(parents=True, exist_ok=True)
            f = {"name": a.name.strip()[:255], "mime": mime, "size": len(raw), "filename": uuid.uuid4().hex + ext, "text": ""}
            out.append(f)
            (IMAGES_DIR / f["filename"]).write_bytes(raw)
            if mime in DOC_TYPES:
                try:
                    f["text"] = extract(IMAGES_DIR / f["filename"], mime)
                except DocTextError as e:
                    raise HTTPException(422, detail={"code": e.code, "params": e.params}) from e
    except BaseException:
        remove_files(f["filename"] for f in out)
        raise
    return out


def _file_parts(f: dict, asked: bool, pieces: int, can_see: bool) -> tuple[str, list[str]]:
    """What the AI gets of one file: (a line for the text of the message, its pictures as base64 JPEGs)."""
    name = f["name"] or "-"
    if f["mime"] in DOC_TYPES:
        text = f["text"].strip()
        if not text:
            return f"【附件「{name}」：没有读到文字（可能是扫描版 PDF 或图片做的文件）】", []
        limit = DOC_CHARS if asked else HISTORY_DOC_CHARS
        cut = "\n……（后面省略）" if len(text) > limit else ""
        return f"【附件「{name}」的内容】\n{text[:limit]}{cut}", []
    if not can_see:  # an earlier picture, for an AI that reads none: the conversation goes on without it
        return f"【附件图片「{name}」：当前的 AI 看不了图片】", []
    try:
        pics = _jpegs(IMAGES_DIR / f["filename"])
    except MediaError:
        return f"【附件图片「{name}」：读取失败】", []
    if len(pics) > pieces:
        if not asked:
            return f"【附件图片「{name}」：之前的问题里发过，这次没有再发送】", []
        pics = pics[:pieces]
    return f"【附件图片「{name}」，见图】", pics


def ai_messages(db: sqlite3.Connection, thread_id: int, can_see: bool, prefix: str = "offer") -> list[dict]:
    """The latest turns of the conversation, its last message the question asked, with their files: documents as text,
    images as pictures (message["images"], see llm.py): all of the question's, those of earlier ones while they fit."""
    rows = [dict(r) for r in db.execute(
        f"SELECT id, role, content FROM (SELECT id, role, content FROM {prefix}_chats WHERE thread_id = ? ORDER BY id DESC LIMIT ?)"
        " ORDER BY id", (thread_id, HISTORY_MESSAGES + 1))]
    files = files_of(db, [r["id"] for r in rows], prefix)
    out, budget = [], HISTORY_PIECES
    for i in range(len(rows) - 1, -1, -1):  # the latest first: the pictures of the latest questions go along
        r, asked = rows[i], i == len(rows) - 1
        lines, images = [r["content"]], []
        for f in files.get(r["id"], []):
            line, pics = _file_parts(f, asked, QUESTION_PIECES - len(images) if asked else budget, can_see or asked)
            lines.append(line)
            images += [("image/jpeg", p) for p in pics]
            if not asked:
                budget -= len(pics)
        msg = {"role": r["role"], "content": "\n\n".join(x for x in lines if x)}
        if images:
            msg["images"] = images
        out.append(msg)
    return out[::-1]


def thread_view(db: sqlite3.Connection, offer_id: int, thread_id: int) -> dict:
    """{thread_id, messages, running, threads}: one conversation (each message with its files), and the list on the left."""
    messages = [dict(r) for r in db.execute(
        "SELECT id, role, content, model, created_at FROM offer_chats WHERE thread_id = ? ORDER BY id", (thread_id,))]
    files = files_of(db, [m["id"] for m in messages])
    for m in messages:
        m["files"] = [{k: f[k] for k in ("id", "name", "mime", "size")} for f in files.get(m["id"], [])]
    with _lock:
        running = thread_id in _running
    return {"thread_id": thread_id, "messages": messages, "running": running, "threads": thread_list(db, offer_id)}


@router.get("/{offer_id}/chats")
def list_threads(offer_id: int, db: sqlite3.Connection = Depends(get_db)):
    fetch_offer(db, offer_id)
    return thread_list(db, offer_id)


@router.get("/{offer_id}/chats/{thread_id}")
def read_thread(offer_id: int, thread_id: int, db: sqlite3.Connection = Depends(get_db)):
    fetch_thread(db, offer_id, thread_id)
    return thread_view(db, offer_id, thread_id)


@router.post("/{offer_id}/chats")
def ask(offer_id: int, payload: ChatIn, db: sqlite3.Connection = Depends(get_db), lang: str = Depends(get_lang)):
    """Asks the AI in a conversation (thread_id null: a new one, titled by this question). It takes a while: the answer
    comes in this response -> thread_view."""
    offer = fetch_offer(db, offer_id)
    if payload.thread_id is not None:
        thread_id = fetch_thread(db, offer_id, payload.thread_id)["id"]
    provider, model = chat_ai(db, payload)
    saved = save_files(payload.attachments)  # a file refused: nothing else happens
    if payload.thread_id is None:
        now = now_iso()
        title = payload.text or "、".join(f["name"] for f in saved)
        thread_id = db.execute("INSERT INTO offer_chat_threads (offer_id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                               (offer_id, title.replace("\n", " ")[:80], now, now)).lastrowid
        db.commit()
    with _lock:
        if thread_id in _running:
            remove_files(f["filename"] for f in saved)
            raise HTTPException(409, detail={"code": "errors.chat_running"})
        _running.add(thread_id)
    try:
        question_id = db.execute(
            "INSERT INTO offer_chats (offer_id, thread_id, role, content, created_at) VALUES (?, ?, 'user', ?, ?)",
            (offer_id, thread_id, payload.text, now_iso())).lastrowid
        for f in saved:
            db.execute("INSERT INTO offer_chat_files (chat_id, name, mime, size, filename, text, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (question_id, f["name"], f["mime"], f["size"], f["filename"], f["text"], now_iso()))
        db.execute("UPDATE offer_chat_threads SET updated_at = ? WHERE id = ?", (now_iso(), thread_id))
        db.commit()
        today = datetime.now()
        system = PROMPT.format(company=offer["company"], today=today.date().isoformat(), weekday=WEEKDAYS[today.weekday()],
                               note_lang=NOTE_LANG[lang]) + output_rule(lang)
        system += "\n\n===== 资料 =====\n" + offer_brief(db, offer)
        try:
            messages = ai_messages(db, thread_id, can_see=provider != "deepseek")
            out = _chat([{"role": "system", "content": system}, *messages], model, temperature=0.4, call={"provider": provider})
            text = str(out.get("text") or "").strip()
            if not text:
                raise HTTPException(502, detail={"code": "errors.chat_empty"})
        except (ResearchError, HTTPException) as e:
            # the question is taken back with its files (the page puts them in the box again); a new conversation it
            # began goes with it
            db.execute("DELETE FROM offer_chats WHERE id = ?", (question_id,))
            if payload.thread_id is None:
                db.execute("DELETE FROM offer_chat_threads WHERE id = ?", (thread_id,))
            db.commit()
            remove_files(f["filename"] for f in saved)
            if isinstance(e, HTTPException):
                raise
            raise HTTPException(502, detail={"code": e.code, "params": e.params}) from e
        db.execute("INSERT INTO offer_chats (offer_id, thread_id, role, content, model, created_at) VALUES (?, ?, 'assistant', ?, ?, ?)",
                   (offer_id, thread_id, text[:40000], model, now_iso()))
        db.commit()
    finally:
        with _lock:
            _running.discard(thread_id)
    return thread_view(db, offer_id, thread_id)


@router.get("/{offer_id}/chats/files/{file_id}")
def chat_file(offer_id: int, file_id: int, download: bool = False, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT f.* FROM offer_chat_files f JOIN offer_chats c ON c.id = f.chat_id WHERE f.id = ? AND c.offer_id = ?",
                     (file_id, offer_id)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "errors.image_not_found"})
    return serve(dict(row), download)


def chat_filenames(db: sqlite3.Connection, column: str, value: int) -> list[str]:
    """The stored files of an offer's conversations (column "offer_id") or of one (column "thread_id"): their rows go
    with the conversation (cascade), the files have to be removed by hand."""
    return [r["filename"] for r in db.execute(
        f"SELECT f.filename FROM offer_chat_files f JOIN offer_chats c ON c.id = f.chat_id WHERE c.{column} = ?", (value,))]


@router.delete("/{offer_id}/chats/{thread_id}")
def delete_thread(offer_id: int, thread_id: int, db: sqlite3.Connection = Depends(get_db)):
    fetch_thread(db, offer_id, thread_id)
    with _lock:
        if thread_id in _running:
            raise HTTPException(409, detail={"code": "errors.chat_running"})
    files = chat_filenames(db, "thread_id", thread_id)
    db.execute("DELETE FROM offer_chat_threads WHERE id = ?", (thread_id,))
    db.commit()
    remove_files(files)
    return thread_list(db, offer_id)
