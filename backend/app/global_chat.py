"""询问 AI page (/ask): a chat with the AI chosen on the settings page about the whole job hunt, not one company — what to
do this week, which company first, what is due soon, how the companies compare. Each question goes with an overview of
every company (overview: status, deadline, next step, the open to-dos and what the user waits for from its AI 分析, the
公司背调 score, pay), the 日程 of all companies around today, the user's ES (es_brief without a company: the base versions),
and the full brief (offer_chat.offer_brief) of the companies the conversation names (mentioned), so a question about one
of them is answered from what the app knows of it.

Conversations, files and the one-question-at-a-time rule work as on the offer detail page (offer_chat.py), in the
global_chat_* tables.
"""
import re
import sqlite3
import threading
import unicodedata
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException

from .analyze import analysis_dict
from .database import get_db, now_iso
from .i18n import get_lang, output_rule
from .llm import active_provider
from .offer_chat import ai_messages, es_brief, files_of, offer_brief, remove_files, save_files
from .research import SALARY_MARK, ResearchError, _chat, benchmark, model_name, relative_score
from .schedules import DEAD_STATUSES, NOTE_LANG, WEEKDAYS, schedule_dict
from .schemas import ACTIVE_STATUSES, STATUS_LABELS, ChatIn
from .uploads import serve

router = APIRouter(prefix="/api/chats")

OVERVIEW_CHARS = 60000  # the list of companies
BRIEF_CHARS = 20000  # the full brief of each company the conversation names
MENTIONED = 3  # companies given in full
MENTION_MESSAGES = 4  # the latest questions of the conversation looked through for company names
NAME_HEAD = 4  # a company is named by this many first characters of its name (all of a shorter one)
TODOS = 6  # open to-dos listed per company
WAITING = 3
SCHEDULE_PAST_DAYS = 7
SCHEDULE_DAYS = 60
# what a company name may carry that the user leaves out when they write it
CORP_WORDS = re.compile(r"株式会社|有限会社|合同会社|合資会社|一般社団法人|（株）|\(株\)|㈱|\b(?:Inc|Co|Ltd|Corp|LLC|K\.K)\b\.?|,", re.I)

PROMPT = """你是一名熟悉日本求职（新卒・中途）的求职顾问，在帮一名在日本求职的求职者统筹整个求职：同时在推进的多家公司、日程安排、优先顺序和取舍。今天是 {today}（{weekday}）。
求职者可能附上图片（截图、照片）或文件（文件内容以文字附在问题后面），回答时结合它们。
系统消息的最后是这个应用里的资料：所有公司的一览（状态、截止、求职者记下的下一步、AI 分析出的未完成待办和在等对方的事、公司背调评分、待遇）、所有公司前后一段时间的日程、求职者的 ES（基础版写的是求职者本人的经历、自我PR、学チカ等），以及对话里提到的公司的详细资料。
回答求职者的问题：
- 跨公司的问题（这周要做什么、先处理哪家、哪些快截止、日程怎么排、有没有冲突）：把各家公司的事放在一起，按时间和轻重缓急排列，每一项写明是哪家公司。
- 被问到「接下来该做什么」时：先列已经过期或 3 天内到期的待办和日程，再列在等对方回复、等太久要跟进的事，最后给整体安排上的建议。
- 比较公司、决定接受或辞退、该把精力放在哪里时：根据资料里的状态、待遇、背调评分和求职者的情况讲清楚理由；资料不够时说明还缺什么。
- 问到某一家公司的细节时，以那家公司的「详细资料」为准；一览里有、但没有详细资料的公司，只能根据一览回答，需要更多时建议在问题里写出公司名，或到那家公司详情页的「询问 AI」去问。
- 要准备面试回答、自我介绍、志望动机或 ES 文案时，以 ES 里写的经历和事实为依据；不要编造 ES 里没有的经历、数字或资格，资料不够时说清楚需要求职者补充什么。
- 资料里没有的信息直接说没有，不要编造日期、联系人、选考流程或公司情况；可以给一般性的建议，但要说明这是一般情况。
- 简洁，用 Markdown 排版（小标题、列表、表格、**加粗**），不要写来源编号。
- 用{note_lang}回答；公司名、制度名等专有名词保留日文原文；求职者要日语邮件、话术或 ES 文案时，那部分用自然的日语写。
只输出一个 JSON 对象：{{"text": "回答（Markdown）"}}"""

_running: set[int] = set()  # conversations whose question is being answered
_lock = threading.Lock()


def _yen(n: int | None) -> str:
    return f"{n / 10000:.1f}万" if n is not None else ""


def _company_lines(o: dict, analysis: dict | None, score: int | None) -> list[str]:
    """One company of the overview: a head line, then its open to-dos and what the user waits for."""
    bits = [STATUS_LABELS.get(o["status"], o["status"]), o["source"]]
    if o["position"]:
        bits.insert(0, o["position"])
    if o["salary_min"] is not None or o["salary_max"] is not None:
        lo, hi = _yen(o["salary_min"]), _yen(o["salary_max"])
        bits.append(f"月薪 {lo}–{hi}" if lo and hi and lo != hi else f"月薪 {lo or hi}")
    if o["location"]:
        bits.append(o["location"])
    if o["deadline"]:
        bits.append(f"截止 {o['deadline']}")
    if score is not None:
        bits.append(f"背调评分 {score}")
    if o["rating"]:
        bits.append(f"求职者评分 {o['rating']}/5")
    lines = [f"- 「{o['company']}」（id {o['id']}）：" + " · ".join(b for b in bits if b)]
    if o["status"] in DEAD_STATUSES:
        return lines
    if o["next_action"]:
        lines.append(f"  - 求职者记下的下一步：{o['next_action']}" + (f"（{o['next_action_at']}）" if o["next_action_at"] else ""))
    salary = (o["notes"] or "").partition(SALARY_MARK)[2].strip()
    if salary and o["salary_min"] is None and o["salary_max"] is None:
        lines.append(f"  - 待遇：{salary[:200]}")
    if analysis:
        if analysis.get("summary"):
            lines.append(f"  - AI 分析概要：{analysis['summary'][:240]}")
        todos = [a for a in analysis.get("actions", []) if not a.get("confirmed_at")]
        for a in todos[:TODOS]:
            due = f"，期限 {a['due']}" if a.get("due") else ""
            lines.append(f"  - 待办[{a.get('priority', '')}{due}] {a['title']}")
        if len(todos) > TODOS:
            lines.append(f"  - ……还有 {len(todos) - TODOS} 项待办")
        confirmed = analysis.get("waiting_confirmed") or {}
        for w in [w for w in analysis.get("waiting", []) if w not in confirmed][:WAITING]:
            lines.append(f"  - 在等对方：{w[:200]}")
    return lines


def overview(db: sqlite3.Connection) -> str:
    """Every company in a few lines, the open ones first, and the 日程 of all of them around today, as prompt text."""
    order = {s: i for i, s in enumerate((*ACTIVE_STATUSES, "casual", "es", "accepted", *DEAD_STATUSES))}
    offers = sorted((dict(r) for r in db.execute("SELECT * FROM offers")),
                    key=lambda o: (order.get(o["status"], len(order)), o["deadline"] or "9999", o["company"]))
    if not offers:
        return "【公司一览】\n还没有添加任何公司。"
    analyses = {r["offer_id"]: analysis_dict(r) for r in db.execute("SELECT * FROM message_analyses")}
    bench = benchmark(db)
    scores = {r["company"]: relative_score(r["score"], bench) for r in db.execute("SELECT company, score FROM company_reports")}
    counts: dict[str, int] = {}
    for o in offers:
        counts[o["status"]] = counts.get(o["status"], 0) + 1
    head = "、".join(f"{STATUS_LABELS.get(s, s)} {n}" for s, n in counts.items())
    lines, left = [], OVERVIEW_CHARS
    for o in offers:
        block = "\n".join(_company_lines(o, analyses.get(o["id"]), scores.get(o["company"])))
        if len(block) > left:
            lines.append(f"……还有 {len(offers) - len(lines)} 家公司没有列出")
            break
        lines.append(block)
        left -= len(block)
    parts = [f"【公司一览】共 {len(offers)} 家：{head}\n" + "\n".join(lines)]

    now = datetime.now()
    since = (now - timedelta(days=SCHEDULE_PAST_DAYS)).date().isoformat()
    until = (now + timedelta(days=SCHEDULE_DAYS)).date().isoformat()
    rows = [schedule_dict(r) for r in db.execute(
        "SELECT s.*, o.company FROM schedules s JOIN offers o ON o.id = s.offer_id"
        f" WHERE o.status NOT IN ({','.join('?' * len(DEAD_STATUSES))}) AND s.start_at >= ? AND s.start_at < ?"
        " ORDER BY s.start_at, s.id", (*DEAD_STATUSES, since, until))]
    if rows:
        stamp = now.isoformat(timespec="minutes")
        out = []
        for s in rows:
            when = s["start_at"][:10] if s["all_day"] else s["start_at"][:16].replace("T", " ")
            state = "已完成" if s["done"] else ("已过去" if (s["end_at"] or s["start_at"]) < stamp else "未到")
            day = datetime.fromisoformat(s["start_at"][:10]).weekday()
            out.append(f"- [{state}] {when}（{WEEKDAYS[day]}）「{s['company']}」{'截止' if s['due'] else s['type']}：{s['title']}"
                       + (f" / {s['location']}" if s["location"] else ""))
        parts.append(f"【所有公司的日程（{since} ～ {until}）】\n" + "\n".join(out))
    return "\n\n".join(parts)


def _plain(text: str) -> str:
    """For matching names: full-width letters as half-width (ＡＺＡＰＡ = AZAPA), no spaces, lower case."""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text)).lower()


def _core(company: str) -> str:
    return _plain(CORP_WORDS.sub("", unicodedata.normalize("NFKC", company)))


def mentioned(db: sqlite3.Connection, texts: list[str]) -> list[dict]:
    """The companies named in these questions (the latest first), by their name without 株式会社 and the like, or its
    first NAME_HEAD characters (AZAPA for ＡＺＡＰＡエンジニアリング): the company named in the latest question comes first,
    then where in it the name stands; at most MENTIONED."""
    plain = [_plain(t) for t in texts]
    found: dict[int, tuple[int, int, dict]] = {}
    for o in (dict(r) for r in db.execute("SELECT * FROM offers")):
        head = _core(o["company"])[:NAME_HEAD]
        if len(head) < 2:
            continue
        for i, text in enumerate(plain):
            at = text.find(head)
            if at >= 0:
                found[o["id"]] = (i, at, o)
                break
    return [o for _, _, o in sorted(found.values(), key=lambda x: (x[0], x[1]))][:MENTIONED]


def brief(db: sqlite3.Connection, thread_id: int) -> str:
    """What goes with a question: the overview, the user's ES and the companies the conversation names."""
    texts = [r["content"] for r in db.execute(
        "SELECT content FROM global_chats WHERE thread_id = ? AND role = 'user' ORDER BY id DESC LIMIT ?",
        (thread_id, MENTION_MESSAGES))]
    parts = [overview(db)]
    if es := es_brief(db, None):
        parts.append(es)
    for o in mentioned(db, texts):
        text = offer_brief(db, o, base_es=False)  # the base ES is sent once, above
        cut = "\n……（后面省略）" if len(text) > BRIEF_CHARS else ""
        parts.append(f"===== 「{o['company']}」的详细资料 =====\n{text[:BRIEF_CHARS]}{cut}")
    return "\n\n".join(parts)


def thread_list(db: sqlite3.Connection) -> list[dict]:
    """The conversations, the latest first, each with running: a question of it is being answered."""
    with _lock:
        running = set(_running)
    return [{**dict(r), "running": r["id"] in running} for r in db.execute(
        "SELECT t.id, t.title, t.created_at, t.updated_at, COUNT(c.id) AS count FROM global_chat_threads t"
        " LEFT JOIN global_chats c ON c.thread_id = t.id GROUP BY t.id ORDER BY t.updated_at DESC, MAX(c.id) DESC, t.id DESC")]


def fetch_thread(db: sqlite3.Connection, thread_id: int) -> dict:
    row = db.execute("SELECT * FROM global_chat_threads WHERE id = ?", (thread_id,)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "errors.chat_not_found"})
    return dict(row)


def thread_view(db: sqlite3.Connection, thread_id: int) -> dict:
    """{thread_id, messages, running, threads}: one conversation (each message with its files), and the list on the left."""
    messages = [dict(r) for r in db.execute(
        "SELECT id, role, content, model, created_at FROM global_chats WHERE thread_id = ? ORDER BY id", (thread_id,))]
    files = files_of(db, [m["id"] for m in messages], "global")
    for m in messages:
        m["files"] = [{k: f[k] for k in ("id", "name", "mime", "size")} for f in files.get(m["id"], [])]
    with _lock:
        running = thread_id in _running
    return {"thread_id": thread_id, "messages": messages, "running": running, "threads": thread_list(db)}


@router.get("")
def list_threads(db: sqlite3.Connection = Depends(get_db)):
    return thread_list(db)


@router.get("/{thread_id}")
def read_thread(thread_id: int, db: sqlite3.Connection = Depends(get_db)):
    fetch_thread(db, thread_id)
    return thread_view(db, thread_id)


@router.post("")
def ask(payload: ChatIn, db: sqlite3.Connection = Depends(get_db), lang: str = Depends(get_lang)):
    """Asks the AI in a conversation (thread_id null: a new one, titled by this question). It takes a while: the answer
    comes in this response -> thread_view."""
    if payload.thread_id is not None:
        thread_id = fetch_thread(db, payload.thread_id)["id"]
    saved = save_files(payload.attachments)  # a file refused: nothing else happens
    if payload.thread_id is None:
        now = now_iso()
        title = payload.text or "、".join(f["name"] for f in saved)
        thread_id = db.execute("INSERT INTO global_chat_threads (title, created_at, updated_at) VALUES (?, ?, ?)",
                               (title.replace("\n", " ")[:80], now, now)).lastrowid
        db.commit()
    with _lock:
        if thread_id in _running:
            remove_files(f["filename"] for f in saved)
            raise HTTPException(409, detail={"code": "errors.chat_running"})
        _running.add(thread_id)
    try:
        question_id = db.execute("INSERT INTO global_chats (thread_id, role, content, created_at) VALUES (?, 'user', ?, ?)",
                                 (thread_id, payload.text, now_iso())).lastrowid
        for f in saved:
            db.execute("INSERT INTO global_chat_files (chat_id, name, mime, size, filename, text, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (question_id, f["name"], f["mime"], f["size"], f["filename"], f["text"], now_iso()))
        db.execute("UPDATE global_chat_threads SET updated_at = ? WHERE id = ?", (now_iso(), thread_id))
        db.commit()
        today = datetime.now()
        system = PROMPT.format(today=today.date().isoformat(), weekday=WEEKDAYS[today.weekday()],
                               note_lang=NOTE_LANG[lang]) + output_rule(lang)
        system += "\n\n===== 资料 =====\n" + brief(db, thread_id)
        model = model_name()
        try:
            messages = ai_messages(db, thread_id, can_see=active_provider() != "deepseek", prefix="global")
            out = _chat([{"role": "system", "content": system}, *messages], model, temperature=0.4)
            text = str(out.get("text") or "").strip()
            if not text:
                raise HTTPException(502, detail={"code": "errors.chat_empty"})
        except (ResearchError, HTTPException) as e:
            # the question is taken back with its files (the page puts them in the box again); a new conversation it
            # began goes with it
            db.execute("DELETE FROM global_chats WHERE id = ?", (question_id,))
            if payload.thread_id is None:
                db.execute("DELETE FROM global_chat_threads WHERE id = ?", (thread_id,))
            db.commit()
            remove_files(f["filename"] for f in saved)
            if isinstance(e, HTTPException):
                raise
            raise HTTPException(502, detail={"code": e.code, "params": e.params}) from e
        db.execute("INSERT INTO global_chats (thread_id, role, content, model, created_at) VALUES (?, 'assistant', ?, ?, ?)",
                   (thread_id, text[:40000], model, now_iso()))
        db.commit()
    finally:
        with _lock:
            _running.discard(thread_id)
    return thread_view(db, thread_id)


@router.get("/files/{file_id}")
def chat_file(file_id: int, download: bool = False, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM global_chat_files WHERE id = ?", (file_id,)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "errors.image_not_found"})
    return serve(dict(row), download)


@router.delete("/{thread_id}")
def delete_thread(thread_id: int, db: sqlite3.Connection = Depends(get_db)):
    fetch_thread(db, thread_id)
    with _lock:
        if thread_id in _running:
            raise HTTPException(409, detail={"code": "errors.chat_running"})
    files = [r["filename"] for r in db.execute(
        "SELECT f.filename FROM global_chat_files f JOIN global_chats c ON c.id = f.chat_id WHERE c.thread_id = ?", (thread_id,))]
    db.execute("DELETE FROM global_chat_threads WHERE id = ?", (thread_id,))
    db.commit()
    remove_files(files)
    return thread_list(db)
