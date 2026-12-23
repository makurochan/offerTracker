"""AI 分析: reads the messages and the mails of a company together and says what the user still has to do about them (one DeepSeek call).

The 消息 tab and the 邮件 tab show the same analysis: a company talks to the user on the job site and by mail, so one thing may
be said in both, and the to-dos have to be worked out from both. The latest analysis of each company is saved (message_analyses)
so it is still there after a restart. The user confirms each to-do (已确认) on its own once read and the page folds that card.
Besides what was written the model is told what the user already did (replies queued or sent, 日程 and エントリーシート that
are on file), so it lists only what is still open.

What was read is remembered (analyzed), and a message or mail is handed to the model only once: the next analysis is incremental,
it gets the saved one (summary, to-dos with their ids, what is awaited) and only the new messages and mails, and answers with the
new to-dos, the old ones the news made obsolete (resolved) and the updated waiting list. "Analyze from scratch" (full) reads it all
again. analyze_all does the incremental analysis for every company that has something new.

Saved result: {summary, actions: [{id, title, detail, kind, priority, due, advised, source, ref_id, url, confirmed_at}], schedules: [{id,
type, title, start_at, end_at, all_day, due_time, location, url, note, source, ref_id, quote, state, schedule_id, done_at}], waiting,
mypage: {url, account, password, source, ref_id} | null, analyzed: {message: [ids], mail: [ids]}}. A 日程 is only a candidate (state None) until the user adds it to the 日程 tab ("added") or
ignores it. 已完成: confirmed_at of a to-do, done_at of a 日程 (one on the 日程 tab follows that 日程's own done, which
marking it 已完成 here sets too; the 已确认 of a to-do leaves the 日程 it was put on the calendar as alone). advised = the earlier day the company recommends a to-do to be done by (None without one); due_time = the clock
time ("10:00") of a 截止 that has one (a 截止日程 itself keeps the day only); one that is over is not listed (the same rule as reading a single message), and get_analysis tells which are on the calendar already. source is "message" or "mail", ref_id the id in that table (what the to-do comes from).
mypage = the login of the company's own 採用マイページ as the messages and mails give it; saving an analysis puts it into the
company's 会社マイページ card only when the user confirms it on the AI 分析 page (apply_mypage); get_analysis tells which
fields the card does not hold yet (differs).
A 视频分析 (media.py) adds to-dos too: source "media", ref_id the file (offer_images), contact = an address the video gives
to write to; reading the messages and mails again keeps them, and a later incremental run may mark them done (resolved).
resolved = what a later run found done, cancelled or replaced: [{id, type: "action" | "schedule", item (as it was), reason, source,
ref_id (the message or mail that says so, or null), resolved_at}]. It is kept, not deleted: the user can check the reason and take
it back (restore_resolved). quote_ok = whether the program found the quote in the text of its source (None: no quote was given).
Every run is recorded in analysis_runs (log_run), for evaluation.
Older analyses lack some keys (message_id instead of source / ref_id, no ids, latest_message_id / latest_mail_id instead of analyzed,
one confirmed_at for the whole analysis in its row): see get_analysis.
"""
import hashlib
import json
import secrets
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Body, Depends, HTTPException

from .database import connect, get_db, now_iso, save_settings
from .i18n import get_lang, output_rule
from .research import ResearchError, _chat, model_name
from .schedules import (NOTE_LANG, SCHEDULE_FIELDS, WEEKDAYS, answer_url, clip, insert_schedule, is_past, local_iso, locate, mask_urls, normalize,
                        read_when, same_schedule, schedule_from_answer, schedules_changed, unmask)
from .schemas import STATUS_LABELS, ScheduleIn
from .sync.base import get_login

router = APIRouter(prefix="/api")

ITEM_CHARS = 3000  # per message
TOTAL_CHARS = 24000  # all messages together; the newest are kept
CALENDAR_BEFORE = 90  # days of the date table before today (a relative deadline counts from the message's day)
CALENDAR_AFTER = 35
MAX_ACTIONS = 12
MAX_WAITING = 5
PRIORITIES = ("high", "medium", "low")
KINDS = ("reply", "contact", "submit", "test", "attend", "prepare", "other")
OUTBOX_STATE = {"pending": "待发送（预定 {send_at}）", "sending": "发送中", "sent": "已发送（{sent_at}）"}
SOURCES = ("message", "mail")
ITEM_IDS = {  # the ids of what an analysis can read, per source (? = offer id)
    "message": "SELECT id FROM messages WHERE offer_id = ?",
    "mail": "SELECT id FROM emails WHERE offer_id = ? AND excluded = 0",
}
MAX_KEPT = 2 * MAX_ACTIONS  # to-dos of an incremental analysis: the earlier ones that still stand plus the new ones
MAX_SCHEDULES = 15  # 日程 the model may list in one run
MAX_SCHEDULES_KEPT = 2 * MAX_SCHEDULES
MAX_RESOLVED = 50  # resolved to-dos and 日程 an analysis keeps, the newest (analysis_runs has them all)
SCHEDULE_KEYS = ("type", "title", "start_at", "end_at", "all_day", "due", "location", "url", "note")
MYPAGE_FIELDS = ("url", "account", "password")  # the analysis' mypage -> the offer's mypage_url / mypage_account / mypage_password

INCREMENTAL_RULES = """- 这是增量分析：「之前的分析」是读完更早的往来后得出的结论，「新往来」只含这之后新增的消息和邮件，更早的往来不再提供。
- actions 和 schedules 只列由新往来产生的新条目；之前的待办和日程（带编号）不要重复列，即使还没做。
- resolved：之前的待办或日程里，已被新往来、「求职者已有的日程」或「已安排 / 已发送的回复」做完、取消、改期、失效或取代的，写出它的编号、一句理由（语言同 summary），以及说明这一点的那条新往来的 source、ref_id（规则同 actions；依据是「求职者已有的日程」或「已安排 / 已发送的回复」时两个都填 null）；仍然有效的、拿不准的不要写。
- waiting：写更新后的完整「等对方」列表（之前在等的事如已有结果就去掉，新出现的加上）。
- summary：写更新后的整体概况（结合之前的分析和新往来）。
"""
RESOLVED_EXAMPLE = ', "resolved": [{"id": "ab12cd34", "reason": "对方已取消面谈", "source": "mail", "ref_id": 130}]'

ANALYZE_PROMPT = """你是求职者的任务助手。下面是求职者与公司「{company}」的往来（旧→新）：招聘平台上的站内消息（标题写「消息#编号」）和求职者邮箱里的邮件（标题写「邮件#编号」），请分析求职者现在还需要做什么。
规则：
{incremental}- 只依据消息和邮件原文以及给出的资料，不要编造里面没有的要求、日期或链接。
- 同一件事常会在消息和邮件里各说一次（如平台通知 + 邮件副本），只列一项，来源取最新、最完整的那条。
- actions 只列求职者本人还没做、需要去做的事：回复 / 选择面谈日程 / 报名，提交材料 / ES，动画视聴、适性检查 / Web テスト 的受検，出席面试 / 说明会 / 面谈，マイページ登录 / 注册，面谈前要准备的东西等。每件事单独一项，即使截止日相同。
- 已经处理过的不要列：求职者在它之后发过回复（标了「求职者（我）」的消息 / 邮件），或「已安排 / 已发送的回复」里已有，就算做完了。「求职者已有的日程」里已登记的面试等不必再提醒登记，但到时要出席、要准备的仍要列。已取消的、已失效的不列。
- 对方还没有确定、要等对方通知的事（等结果、等对方发面谈候选日等）不是求职者要做的，写进 waiting。
- 截止已过、但看不出求职者处理过的，仍然列出，在 detail 里说明已过期、宜尽快联系对方。
- 今天是 {today}（{weekday}曜日）；时间一律是日本当地时间。相对的期限（「受信から7日以内」「明日まで」「来週月曜」）按那条消息 / 邮件的发送日换算成具体日期，查下面的日历，不要心算；「近日中」「できるだけ早く」这类没有确定日子的，due 写 null。
- 日历：{calendar}
- due：这件事的截止或发生的时间，YYYY-MM-DD；有具体时刻时写成 YYYY-MM-DDTHH:MM（原文写了「10:00〆」这样的时刻就必须带上）；没有明确时间写 null。为某场已定时间的活动要做的事（预约 / 报名参加、事前准备）而原文没写它自己的截止时，due 写那场活动开始的时间（最迟要在那之前做完），并在 detail 里说明原文没写截止。
- advised：对方建议 / 推荐在比 due 更早的日子前做完（如「12月25日までに完了することを強く推奨」），或截止前有一段办不了的期间（如「12/28～1/4 は受検できません」）使得实际上要更早做完时，写那个更早的日期，格式同 due；没有就写 null。不要自己估一个。
- priority：high（已过期，或 3 天内到期 / 到时，或拖下去会错过机会）、medium（一周内）、low（其余，包括没有期限的）。
- kind：reply（回复 / 选择日程 / 报名）、contact（求职者要主动发邮件 / 联系对方，如对方说「希望进入选考请另行邮件联系」）、submit（提交材料、ES）、test（适性检查、Web テスト、动画视聴的受検）、attend（出席面试、说明会、面谈）、prepare（准备）、other。
- source、ref_id：这件事来自哪一条，source 填 "message" 或 "mail"，ref_id 填它标题里 # 后面的数字；说不准两个都填 null。
- quote：这件事在那条消息 / 邮件正文里的依据 —— 逐字摘抄原句（不改写、不翻译、不省略中间的字，链接标记照抄），20～120 字。
- url：这件事要打开的链接，只写正文里 〈URL1 域名〉 这样的标记的编号（如 "URL2"），不要自己拼链接；没有对应链接就空字符串。
- title 简短（20 字内），说明要做什么；detail 一两句话：具体做什么、截止 / 时间、要带或要交的东西，必要时引用原文的关键句，不要写链接。
- schedules：求职者要出席或赶上的日历条目 —— 面试 / 面谈 / 说明会 / 笔试 / 实习的时间，以及各种截止（ES 或材料提交、回复 / 报名 / 选日程、动画视聴、适性检查受検期限、マイページ登録）。和 actions 可以同时出现（actions 写要做的事，schedules 写日历上的时间点）。只取文中写明、或能确切换算出来的日期，不要猜；让求职者从多个候选日期里选、还没选定的候选日期不要列（正文里带「✓」的是求职者已选的）；已取消的、时间已经过去的、「求职者已有的日程」里已有的都不要列。最多 {sched_limit} 项。每一项的字段：
{fields}
- schedules 的每一项还要写 source、ref_id（规则同 actions），quote 摘自同一条消息 / 邮件的正文。
- mypage：这家公司自己的招聘マイページ（求职者登录后报名活动、提交 ES、查看选考的网站，如「LIXIL My Page」）的登录信息，只照抄正文里写明的值，不要猜：url 写登录页链接的标记编号（如 "URL3"，没有就空字符串），account 写登录 ID / 会员番号 / 用作 ID 的邮箱地址，password 写（初始 / 临时）密码；ID 和密码原样照抄，不改大小写、不加空格。不要写 OfferBox、TECH OFFER 这类招聘平台本身的账号，也不要写适性检查 / Web テスト受検网站的账号。三项各自分开找：每一项取写出了它具体值的最新那条消息 / 邮件，可以来自不同的消息 / 邮件；后来的消息 / 邮件只说「パスワードは〇〇よりご確認ください」「ご登録のメールアドレス」「ご自身で設定したパスワード」这类、没写出具体值的，不算，仍用更早写明的值（如更早的邮件里发的「仮パスワード」）；整个往来都没写出具体值的那一项才写空字符串。source、ref_id 同 actions（取写着密码的那条，没有密码就取写着 ID 的那条）。往来里没有这类信息时 mypage 写 null。
- summary：一两句话，说明现在进行到哪一步、眼下最要紧的是什么。
- digests：给上面{digest_scope}的每一条消息 / 邮件各写一句要点（40 字内）：对方说了什么、要求求职者做什么、有什么日期；求职者自己发的写他说了什么。source、ref_id 同 actions。只是平台自动通知、没有实际内容的也要写一句（如「平台自动通知：对方查看了你的资料」）。
- summary、title、detail、waiting、digests 的语言：{note_lang}。
- actions 按紧急程度排序，最多 {limit} 项。没有需要求职者做的事时 actions 为空数组，summary 里说明现在只需等待。
只输出一个 JSON 对象：{{"summary": "…", "actions": [{{"title": "回复面谈候选日", "detail": "…", "kind": "reply", "priority": "high", "due": "2026-12-04", "advised": null, "source": "mail", "ref_id": 123, "url": "", "quote": "ご都合のよい日時を12月4日までにご返信ください"}}, {{"title": "適性検査を受検", "detail": "…", "kind": "test", "priority": "medium", "due": "2026-12-08T23:59", "advised": "2026-12-05", "source": "message", "ref_id": 120, "url": "URL1"}}], "schedules": [{{"type": "briefing", "title": "会社説明会", "start_at": "2026-12-16T16:00", "end_at": "2026-12-16T17:15", "all_day": false, "location": "Google Meet", "url": "", "note": "…", "source": "mail", "ref_id": 123, "quote": "12月16日（水）16:00～17:15"}}], "mypage": {{"url": "URL3", "account": "L2027001234", "password": "Ab3dE9xY", "source": "mail", "ref_id": 118}}, "waiting": ["等待一次面談的结果通知"], "digests": [{{"source": "mail", "ref_id": 123, "text": "通知12月16日16:00说明会，需在12月10日前回复是否出席"}}]{resolved}}}"""


PROMPT_HASH = hashlib.sha256((ANALYZE_PROMPT + INCREMENTAL_RULES + RESOLVED_EXAMPLE).encode()).hexdigest()[:12]  # which prompt a recorded run used


def message_text(r: sqlite3.Row) -> str:
    who = "求职者（我）" if r["direction"] == "out" else f"对方 {r['sender']}".strip()
    when = (r["sent_at"] or "时间不详").replace("T", " ")[:16]
    kind = f" · {r['category']}" if r["category"] else ""
    return f"【消息#{r['id']} · {when} · {who}{kind}】\n{(r['body'] or '').strip()[:ITEM_CHARS]}"


def mail_text(r: sqlite3.Row, mine: str) -> str:
    """mine = the user's own address: the replies sent from the app are stored as mails of the company too."""
    sender = " ".join(filter(None, [r["sender_name"], f"<{r['sender_addr']}>" if r["sender_addr"] else ""]))
    who = "求职者（我）" if mine and r["sender_addr"] == mine else f"对方 {sender}".strip()
    when = (r["sent_at"] or "时间不详").replace("T", " ")[:16]
    subject = f" · {r['subject']}" if r["subject"] else ""
    return f"【邮件#{r['id']} · {when} · {who}{subject}】\n{(r['body'] or '').strip()[:ITEM_CHARS]}"


def offer_items(db: sqlite3.Connection, offer_id: int, mine: str) -> list[tuple[str, sqlite3.Row, str]]:
    """The messages and mails of a company as (source, row, text), newest first: the one timeline both tabs share."""
    items = [("message", r, message_text(r)) for r in db.execute("SELECT * FROM messages WHERE offer_id = ?", (offer_id,))]
    items += [("mail", r, mail_text(r, mine)) for r in db.execute("SELECT * FROM emails WHERE offer_id = ? AND excluded = 0", (offer_id,))]
    items.sort(key=lambda it: (it[1]["sent_at"] or "", it[1]["id"]), reverse=True)
    return items


def pick_items(items: list[tuple[str, sqlite3.Row, str]], oldest: bool = False) -> list[tuple[str, sqlite3.Row, str]]:
    """What the model reads out of items (newest first), oldest first: all of it while it fits, else the newest
    (oldest=True: the oldest, so an incremental run never reads a mail after a newer one; the rest stays new for the next run)."""
    picked, used = [], 0
    for it in (items[::-1] if oldest else items):
        used += min(len(it[1]["body"] or ""), ITEM_CHARS)
        if picked and used > TOTAL_CHARS:
            break
        picked.append(it)
    return picked if oldest else picked[::-1]


def sent_day(value: str | None) -> date | None:
    """The day of a sent_at; None when it is missing or not ISO (a site time that could not be read is stored as it was)."""
    try:
        return date.fromisoformat((value or "")[:10])
    except ValueError:
        return None


def same_action(a: dict, b: dict) -> bool:
    """Two to-dos are the same thing: the same title, or the same source, kind and due."""
    return a["title"] == b["title"] or bool(a["source"]) and (a["source"], a["ref_id"], a["kind"], a["due"]) == (b["source"], b["ref_id"], b["kind"], b["due"])


def new_ids(db: sqlite3.Connection, offer_id: int, analysis: dict | None) -> dict[str, list[int]]:
    """The ids of the messages and mails of a company that the saved analysis has not read."""
    seen = {s: set(analysis["analyzed"][s]) if analysis else set() for s in SOURCES}
    return {s: [r[0] for r in db.execute(ITEM_IDS[s], (offer_id,)) if r[0] not in seen[s]] for s in SOURCES}


def pending_offers(db: sqlite3.Connection) -> list[tuple[int, str, dict[str, list[int]]]]:
    """The companies with something the analysis has not read yet, as (offer id, company, new_ids)."""
    out = []
    for o in db.execute("SELECT id, company FROM offers ORDER BY id").fetchall():
        new = new_ids(db, o["id"], get_analysis(db, o["id"]))
        if new["message"] or new["mail"]:
            out.append((o["id"], o["company"], new))
    return out


def previous_text(previous: dict) -> str:
    """The saved analysis as the model reads it in an incremental run: its summary, to-dos (with ids) and awaited things."""
    lines = ["之前的分析：", f"概况：{previous['summary']}"]
    if previous["actions"]:
        lines.append("待办（[编号] 标题（截止）：说明）：")
        lines += [f"- [{a['id']}] {a['title']}" + (f"（截止 {a['due']}）" if a["due"] else "") + (f"（建议 {a['advised']} 前）" if a.get("advised") else "") + (f"：{a['detail']}" if a["detail"] else "")
                  for a in previous["actions"]]
    if previous["schedules"]:
        lines.append("日程（[编号] 时间 类型 标题）：")
        lines += [f"- [{c['id']}] {c['start_at'][:10] if c['all_day'] else c['start_at'][:16].replace('T', ' ')} {c['type']} {c['title']}"
                  for c in previous["schedules"]]
    if previous["waiting"]:
        lines.append("等对方：" + "；".join(previous["waiting"]))
    return "\n".join(lines)


def date_table(first: date, today: date) -> str:
    start = max(first, today - timedelta(days=CALENDAR_BEFORE))
    days = (start + timedelta(days=n) for n in range((today + timedelta(days=CALENDAR_AFTER) - start).days + 1))
    return "，".join(f"{d.isoformat()}({WEEKDAYS[d.weekday()]})" for d in days)


def offer_facts(db: sqlite3.Connection, offer: sqlite3.Row) -> list[str]:
    """What is on file about the offer, so the model does not list what the user has already taken care of."""
    facts = [f"公司：{offer['company']}" + (f"　职位：{offer['position']}" if offer["position"] else ""),
             f"当前状态：{STATUS_LABELS.get(offer['status'], offer['status'])}"]
    if offer["deadline"]:
        facts.append(f"回复期限：{offer['deadline'][:10]}")
    if offer["next_action"]:
        facts.append(f"求职者记的下一步：{offer['next_action']}" + (f"（{offer['next_action_at'][:10]}）" if offer["next_action_at"] else ""))
    schedules = db.execute(
        "SELECT title, start_at, all_day, location FROM schedules WHERE offer_id = ? AND done = 0 ORDER BY start_at LIMIT 15", (offer["id"],)).fetchall()
    if schedules:
        facts.append("求职者已有的日程（未完成）：\n" + "\n".join(
            f"- {r['start_at'][:10] if r['all_day'] else r['start_at'][:16].replace('T', ' ')} {r['title']}" + (f"（{r['location']}）" if r["location"] else "")
            for r in schedules))
    sheets = db.execute(
        "SELECT name, deadline FROM es_versions WHERE offer_id = ? AND status = 'draft' ORDER BY deadline LIMIT 5", (offer["id"],)).fetchall()
    if sheets:
        facts.append("还没提交的エントリーシート：" + "；".join(f"{r['name']}" + (f"（截止 {r['deadline'][:10]}）" if r["deadline"] else "") for r in sheets))
    replies = db.execute(
        "SELECT kind, status, send_at, sent_at, body FROM outbox WHERE offer_id = ? AND status IN ('pending', 'sending', 'sent') ORDER BY id DESC LIMIT 5",
        (offer["id"],)).fetchall()
    if replies:
        facts.append("已安排 / 已发送的回复（新→旧）：\n" + "\n".join(
            f"- {'站内消息' if r['kind'] == 'message' else '邮件'}{OUTBOX_STATE[r['status']].format(send_at=(r['send_at'] or '')[:16].replace('T', ' '), sent_at=(r['sent_at'] or '')[:16].replace('T', ' '))}："
            f"{' '.join(r['body'].split())[:120]}"
            for r in replies))
    return facts


def is_overdue(due: str | None, now: datetime) -> bool:
    """due is YYYY-MM-DD or YYYY-MM-DDTHH:MM; a date alone is late from the next day on."""
    if not due:
        return False
    return due < now.date().isoformat() if len(due) <= 10 else due < now.isoformat(timespec="minutes")


def source_ref(item: dict, ids: dict[str, set[int]]) -> tuple[str | None, int | None]:
    """The message or mail an item of the answer says it comes from; (None, None) when it names none that was read (a number
    the model made up points at nothing)."""
    source = item.get("source") if item.get("source") in ids else None
    try:
        ref_id = int(item.get("ref_id"))
    except (TypeError, ValueError):
        ref_id = None
    return (source, ref_id) if ref_id in ids.get(source, ()) else (None, None)


def when_text(value) -> str | None:
    """A due / advised time of the model's answer as it is saved: YYYY-MM-DD, or YYYY-MM-DDTHH:MM when it has a clock time."""
    when = read_when(value) if value else None
    if when is None:
        return None
    return when.date().isoformat() if len(str(value).strip()) <= 10 else when.isoformat(timespec="minutes")


def action_from_answer(item, urls: list[str], ids: dict[str, set[int]]) -> dict | None:
    """One to-do of the model's answer, cleaned up; None when it is not one (no title). ids = the ids that were read, by source."""
    if not isinstance(item, dict):
        return None
    title = unmask(str(item.get("title") or ""), urls).strip()[:120]
    if not title:
        return None
    due, advised = when_text(item.get("due")), when_text(item.get("advised"))
    if advised and due and advised[:10] >= due[:10]:  # only a day before the deadline says something the deadline does not
        advised = None
    source, ref_id = source_ref(item, ids)
    return {
        "id": secrets.token_hex(4),
        "title": title,
        "detail": unmask(str(item.get("detail") or ""), urls).strip()[:800],
        "kind": item.get("kind") if item.get("kind") in KINDS else "other",
        "priority": item.get("priority") if item.get("priority") in PRIORITIES else "medium",
        "due": due,
        "advised": advised,
        "source": source,
        "ref_id": ref_id,
        "url": answer_url(item.get("url"), urls)[:1000],
        "quote": clip(item, "quote", 600, urls),  # the 消息 / 邮件 tabs mark it in the text
        "confirmed_at": None,
    }


def candidate_from_answer(item, urls: list[str], ids: dict[str, set[int]], now: datetime) -> dict | None:
    """One 日程 of the model's answer as a candidate the user decides on (state: None, "added" or "ignored"; schedule_id once
    added); None when it cannot be one or is over already."""
    s = schedule_from_answer(item, urls)
    if s is None:
        return None
    # a 截止日程 keeps the day only (normalize): the clock time the text gives ("10:00〆") is kept beside it, for the countdown
    due_time = s.start_at.strftime("%H:%M") if s.due and not s.all_day else None
    data = normalize({**s.model_dump(include=set(SCHEDULE_KEYS)), "start_at": local_iso(s.start_at), "end_at": local_iso(s.end_at)})
    if is_past(data, now):
        return None
    source, ref_id = source_ref(item, ids)
    return {"id": secrets.token_hex(4), **data, "due_time": due_time, "source": source, "ref_id": ref_id, "quote": clip(item, "quote", 600, urls),
            "state": None, "schedule_id": None}


def check_quote(item: dict, texts: dict[tuple[str, int], str]) -> None:
    """Looks the quote of a to-do / 日程 up in what was read (texts: (source, id) -> its text) and sets quote_ok. A quote that is
    not in the source the model named but in exactly one other names that one instead: the text is the better evidence."""
    quote = item["quote"]
    if not quote:
        item["quote_ok"] = None
        return
    key = (item["source"], item["ref_id"])
    if key in texts and locate(texts[key], quote):
        item["quote_ok"] = True
        return
    found = [k for k, text in texts.items() if locate(text, quote)]
    if len(found) == 1:
        item["source"], item["ref_id"] = found[0]
    # in several others: it does stand in what was read, but which one it comes from is not known better than before
    item["quote_ok"] = bool(found)


def resolved_from_answer(answered, ids: dict[str, set[int]], urls: list[str]) -> dict[str, dict]:
    """The resolved list of the model's answer: id -> {reason, source, ref_id}."""
    out = {}
    for r in answered if isinstance(answered, list) else ():
        entry = r if isinstance(r, dict) else {"id": r}
        # the model copies the ids as they were shown ([ab12cd34])
        if item_id := str(entry.get("id") or "").strip().strip("[]【】 "):
            source, ref_id = source_ref(entry, ids)
            out[item_id] = {"reason": clip(entry, "reason", 300, urls), "source": source, "ref_id": ref_id}
    return out


def state_of(analysis: dict | None) -> dict:
    """The part of an analysis a run changes, for analysis_runs."""
    return {k: (analysis or {}).get(k) or [] for k in ("actions", "schedules", "waiting")}


def log_run(db: sqlite3.Connection, run: dict, call: dict, answer: dict | None = None, after: dict | None = None,
            changes: dict | None = None, error: dict | None = None) -> None:
    """One row of analysis_runs. Not committed: a run that worked is committed together with the analysis it made."""
    if answer and isinstance(answer.get("mypage"), dict) and answer["mypage"].get("password"):
        answer = {**answer, "mypage": {**answer["mypage"], "password": "***"}}  # the record is for evaluation: no need for it
    values = {**run, "ok": int(error is None), "seconds": call.get("seconds"),
              **{k: None if v is None else json.dumps(v, ensure_ascii=False)
                 for k, v in (("error", error), ("usage", call.get("usage")), ("answer", answer), ("after", after), ("changes", changes))}}
    db.execute(f"INSERT INTO analysis_runs ({', '.join(values)}) VALUES ({', '.join('?' * len(values))})", tuple(values.values()))


def log_restored(db: sqlite3.Connection, offer_id: int, entry: dict) -> None:
    """Marks a resolved item the user took back in the run that resolved it: a later run from scratch drops the item itself.
    The caller commits."""
    for r in db.execute("SELECT id, changes FROM analysis_runs WHERE offer_id = ? AND changes IS NOT NULL ORDER BY id DESC", (offer_id,)).fetchall():
        changes = json.loads(r["changes"])
        hit = next((x for x in changes["resolved"] if x["id"] == entry["id"] and x["resolved_at"] == entry["resolved_at"]), None)
        if hit:
            hit["restored_at"] = now_iso()
            db.execute("UPDATE analysis_runs SET changes = ? WHERE id = ?", (json.dumps(changes, ensure_ascii=False), r["id"]))
            return


def mypage_from_answer(item, urls: list[str], ids: dict[str, set[int]]) -> dict | None:
    """The マイページ login of the model's answer; None when it gives none."""
    if not isinstance(item, dict):
        return None
    found = {"url": answer_url(item.get("url"), urls)[:2000],
             "account": unmask(str(item.get("account") or ""), urls).strip()[:200],
             "password": str(item.get("password") or "").strip()[:200]}
    if not any(found.values()):
        return None
    source, ref_id = source_ref(item, ids)
    return {**found, "source": source, "ref_id": ref_id}


def merge_mypage(old: dict | None, new: dict | None) -> dict | None:
    """What a run found replaces the saved fields it gives; the others stay (a later mail may give only a new password)."""
    if not old:
        return new
    if not new:
        return {**{k: old[k] for k in MYPAGE_FIELDS}, "source": old["source"], "ref_id": old["ref_id"]}
    return {**{k: new[k] or old[k] for k in MYPAGE_FIELDS}, "source": new["source"], "ref_id": new["ref_id"]}


def analyze_offer(db: sqlite3.Connection, offer: sqlite3.Row, lang: str, full: bool = False) -> dict | None:
    """The analysis to save for a company, or None when it has nothing the saved analysis has not read (one DeepSeek call otherwise).

    Incremental unless full (or nothing was analyzed yet): the model gets the saved analysis and the new messages and mails only,
    and its answer is merged into the saved to-dos. full reads everything again; a to-do the user had confirmed and that is listed
    again stays confirmed."""
    old = get_analysis(db, offer["id"])
    # an analysis written in another language is read again in full: an incremental one would keep its old wording
    previous = None if full or (old and old.get("lang", lang) != lang) else old
    mine = (get_login(db, "gmail").get("email") or "").strip().lower()
    items = offer_items(db, offer["id"], mine)
    if not items:
        raise HTTPException(400, detail={"code": "analyze.no_items"})
    seen = {s: set(previous["analyzed"][s]) if previous else set() for s in SOURCES}
    fresh = [it for it in items if it[1]["id"] not in seen[it[0]]]
    if not fresh:
        return None
    picked = pick_items(fresh, oldest=previous is not None)
    now = datetime.now()
    first = min(filter(None, (sent_day(r["sent_at"]) for _, r, _ in picked)), default=now.date())
    system = ANALYZE_PROMPT.format(company=offer["company"], today=now.date().isoformat(), weekday=WEEKDAYS[now.weekday()],
                                   calendar=date_table(first, now.date()), note_lang=NOTE_LANG[lang], limit=MAX_ACTIONS,
                                   incremental=INCREMENTAL_RULES if previous else "", resolved=RESOLVED_EXAMPLE if previous else "",
                                   digest_scope="「新往来」里" if previous else "往来里",
                                   sched_limit=MAX_SCHEDULES, fields=SCHEDULE_FIELDS.format(note_lang=NOTE_LANG[lang])) + output_rule(lang)
    thread, urls = mask_urls("\n\n".join(text for _, _, text in picked))
    context = "\n\n".join(filter(None, ["\n".join(offer_facts(db, offer)), previous_text(previous) if previous else ""]))
    user = f"{context}\n\n{'新往来（旧→新）：' if previous else '往来（旧→新）：'}\n\n{thread}"
    ids = {src: {r["id"] for s, r, _ in picked if s == src} for src in SOURCES}
    model = model_name()
    run = {"offer_id": offer["id"], "mode": "incremental" if previous else "full" if old else "first", "model": model, "lang": lang,
           "prompt": PROMPT_HASH, "input": json.dumps({s: sorted(ids[s]) for s in SOURCES}), "context": context,
           "before": json.dumps(state_of(old), ensure_ascii=False), "started_at": now_iso()}
    call = {"reasoning": "", "content": ""}
    try:
        out = _chat([{"role": "system", "content": system}, {"role": "user", "content": user}], model, temperature=0.2, call=call)
    except ResearchError as e:
        log_run(db, run, call, error={"code": e.code, "params": e.params})
        db.commit()
        raise HTTPException(502, detail={"code": e.code, "params": e.params})
    texts = {(s, r["id"]): "\n".join(filter(None, [r["subject"] if s == "mail" else "", r["body"]])) for s, r, _ in picked}
    answered = out.get("actions")
    found = [a for a in (action_from_answer(i, urls, ids) for i in answered) if a] if isinstance(answered, list) else []
    waiting = out.get("waiting")
    waiting = ([w for w in (unmask(str(w), urls).strip()[:300] for w in waiting) if w][:MAX_WAITING] if isinstance(waiting, list)
               else previous["waiting"] if previous else [])
    summary = unmask(str(out.get("summary") or ""), urls).strip()[:800] or (previous["summary"] if previous else "")
    # one line per message / mail that was read ("mail:123" -> text): the 消息 and 邮件 tabs show it on the folded card;
    # the lines of what was read earlier stay
    digests = dict((old or {}).get("digests") or {})
    for d in out.get("digests") if isinstance(out.get("digests"), list) else ():
        source, ref_id = source_ref(d, ids) if isinstance(d, dict) else (None, None)
        if source and (text := unmask(str(d.get("text") or ""), urls).strip()[:200]):
            digests[f"{source}:{ref_id}"] = text
    answered = out.get("schedules")
    candidates = []
    for c in (candidate_from_answer(i, urls, ids, now) for i in answered[:MAX_SCHEDULES]) if isinstance(answered, list) else ():
        if c and not any(same_schedule(k, c) for k in candidates):
            candidates.append(c)
    for item in found + candidates:
        check_quote(item, texts)
    mypage = mypage_from_answer(out.get("mypage"), urls, ids)
    resolved = resolved_from_answer(out.get("resolved"), ids, urls) if previous else {}
    # judged on the answer itself, before the fallbacks to the saved analysis: an answer with the wrong keys must not mark
    # the new mails as read while nothing was taken from them
    if not (str(out.get("summary") or "").strip() or found or candidates or resolved or mypage
            or (isinstance(out.get("waiting"), list) and out["waiting"])):
        log_run(db, run, call, answer=out, error={"code": "analyze.empty", "params": {}})
        db.commit()
        raise HTTPException(502, detail={"code": "analyze.empty"})
    listed = [x["title"] for x in found + candidates]
    gone = []  # what this run resolved: kept with the reason
    if previous:
        kept = [a for a in previous["actions"] if a["id"] not in resolved]
        gone = [("action", a) for a in previous["actions"] if a["id"] in resolved]
        found = [a for a in found if not any(same_action(k, a) for k in kept)]  # listed again although it was there already
        # a 日程 the user put on the calendar stays listed as such; one that is over is dropped by get_analysis
        kept_schedules = [stored_schedule(c) for c in previous["schedules"] if c["state"] == "added" or c["id"] not in resolved]
        gone += [("schedule", stored_schedule(c)) for c in previous["schedules"] if c["state"] != "added" and c["id"] in resolved]
        candidates = [c for c in candidates if not any(same_schedule(k, c) for k in kept_schedules)]
        analyzed = {s: sorted(seen[s] | ids[s]) for s in SOURCES}
    else:
        # the to-dos a 视频分析 added (source "media") come from no message or mail: reading those again does not drop them
        kept = [a for a in (old["actions"] if old else []) if a["source"] == "media"]
        found = [a for a in found if not any(same_action(k, a) for k in kept)]
        kept_schedules = []
        carry_confirmed(old, found)
        for a in found:  # read again: a to-do that was listed before keeps its countdown
            before = next((o for o in (old["actions"] if old else []) if same_action(o, a)), None)
            if before:
                a["created_at"] = before["created_at"]
        for c in candidates:  # read again: what the user decided on a 日程 listed again stays decided
            before = next((o for o in (old["schedules"] if old else []) if o["state"] and same_schedule(o, c)), None)
            if before:
                c["state"], c["schedule_id"] = before["state"], before["schedule_id"]
            done = next((o for o in (old["schedules"] if old else []) if o.get("done_at") and same_schedule(o, c)), None)
            if done:
                c["done_at"] = done["done_at"]
            seen = next((o for o in (old["schedules"] if old else []) if same_schedule(o, c)), None)
            if seen:  # and its date bar goes on from when it was first found
                c["created_at"] = seen["created_at"]
        analyzed = {s: sorted(r["id"] for src, r, _ in items if src == s) for s in SOURCES}  # what is older than the budget is not read, nor new
    # over the limit, the ignored ones go first, then the latest; the list is shown by time
    schedules = sorted(kept_schedules + candidates, key=lambda c: (c["state"] == "ignored", c["start_at"]))[:MAX_SCHEDULES_KEPT]
    schedules.sort(key=lambda c: c["start_at"])
    actions = kept + found
    # open before confirmed (a cut drops what the user has read already, never a new one), then what is overdue, then the
    # model's priority, then the date (whether one is overdue is not saved: it changes with time)
    actions.sort(key=lambda a: (bool(a["confirmed_at"]), not is_overdue(a["due"], now), PRIORITIES.index(a["priority"]), a["due"] or "9999"))
    actions = actions[:MAX_KEPT if previous else MAX_ACTIONS]
    at = now_iso()
    gone = [{"id": item["id"], "type": kind, "item": stored_action(item) if kind == "action" else item, **resolved[item["id"]], "resolved_at": at}
            for kind, item in gone]
    added = [x["id"] for x in found + candidates]
    known = {x["id"] for x in previous["actions"] + previous["schedules"]} if previous else set()
    log_run(db, run, call, answer=out, after=state_of({"actions": actions, "schedules": schedules, "waiting": waiting}), changes={
        "added": added, "repeated": len(listed) - len(added), "resolved": gone,
        "unknown": sorted(set(resolved) - known)})  # ids the model resolved that are none
    # what earlier runs found stays (a full run may not reach the oldest mails again)
    return {"summary": summary, "actions": actions, "schedules": schedules, "waiting": waiting,
            "resolved": (gone + ((old or {}).get("resolved") or []))[:MAX_RESOLVED],
            "mypage": merge_mypage((old or {}).get("mypage"), mypage), "analyzed": analyzed, "digests": digests, "lang": lang}


def analysis_dict(row: sqlite3.Row) -> dict:
    out = {**json.loads(row["result"]), "created_at": row["created_at"]}
    for i, a in enumerate(out["actions"]):
        a.setdefault("id", f"a{i}")  # saved before to-dos had ids
        a.setdefault("confirmed_at", row["confirmed_at"])  # saved when the analysis was confirmed as a whole
        a.setdefault("ignored_at", None)  # saved before a to-do could be ignored
        a.setdefault("created_at", row["created_at"])  # saved before a to-do kept when it first came up
        if "source" not in a:  # saved when only messages were read: the to-do came from a message
            message_id = a.pop("message_id", None)
            a["source"], a["ref_id"] = ("message", message_id) if message_id else (None, None)
    out.setdefault("resolved", [])  # saved before what a run resolved was kept
    for c in out.get("schedules", []):
        c.setdefault("created_at", row["created_at"])  # saved before a 日程 kept when it was first found
        c.setdefault("done_at", None)  # saved before a 日程 could be marked 已完成
    return out


def carry_confirmed(old: dict | None, actions: list[dict]) -> None:
    """A new analysis lists the open to-dos again: one the user had confirmed stays confirmed (the same title, or the same
    source, kind and due; each old to-do carries over to at most one new one), one ignored stays ignored."""
    left = [a for a in (old["actions"] if old else []) if a["confirmed_at"]]
    for a in actions:
        for o in left:
            if o["title"] == a["title"] or (o["source"] and (o["source"], o["ref_id"], o["kind"], o["due"]) == (a["source"], a["ref_id"], a["kind"], a["due"])):
                a["confirmed_at"], a["ignored_at"] = o["confirmed_at"], o.get("ignored_at")
                left.remove(o)
                break


def get_analysis(db: sqlite3.Connection, offer_id: int) -> dict | None:
    row = db.execute("SELECT * FROM message_analyses WHERE offer_id = ?", (offer_id,)).fetchone()
    if row is None:
        return None
    out = analysis_dict(row)
    latest = {"message": out.pop("latest_message_id", 0), "mail": out.pop("latest_mail_id", 0)}
    out.pop("message_count", None)
    out.pop("mail_count", None)
    if "analyzed" not in out:  # saved before what was read was kept: it is what the ids up to the newest then were
        out["analyzed"] = {s: [r[0] for r in db.execute(f"{ITEM_IDS[s]} AND id <= ?", (offer_id, latest[s]))] for s in SOURCES}
    # a 日程 that is over is not shown; duplicate = the calendar has it already (worked out now: the user may have added it by hand)
    have = [dict(r) for r in db.execute("SELECT id, start_at, type, title, url, done FROM schedules WHERE offer_id = ?", (offer_id,))]
    done_on_tab = {h["id"]: bool(h["done"]) for h in have}
    now = datetime.now()
    out.setdefault("digests", {})  # saved before each message / mail got a line of its own
    # 已完成 of the 等对方 lines, by their text (they have no ids): a line the next analysis words the same stays done
    out["waiting_confirmed"] = {w: at for w, at in (out.get("waiting_confirmed") or {}).items() if w in out["waiting"]}
    # 忽略 of a 等对方 line: it is confirmed too (it waits for nothing any more), this tells it was ignored
    out["waiting_ignored"] = {w: at for w, at in (out.get("waiting_ignored") or {}).items() if w in out["waiting_confirmed"]}
    # done = 已完成: one on the 日程 tab as that 日程 says (it may have been ticked there), otherwise as marked here
    out["schedules"] = [{**c, "duplicate": c["state"] is None and any(same_schedule(h, c) for h in have),
                         "done": done_on_tab[c["schedule_id"]] if c["state"] == "added" and c["schedule_id"] in done_on_tab
                         else bool(c.get("done_at"))}
                        for c in out.get("schedules", []) if not is_past(c, now)]
    # differs = the fields found that the 会社マイページ card does not hold (empty there or something else): 填入 writes them
    if m := out.get("mypage"):
        card = db.execute("SELECT mypage_url, mypage_account, mypage_password FROM offers WHERE id = ?", (offer_id,)).fetchone()
        out["mypage"] = {**m, "differs": [k for k in MYPAGE_FIELDS if m[k] and card and card[f"mypage_{k}"] != m[k]]}
    # every to-do can be put on the calendar: on_calendar = "added" (by its button, the 日程 is still there), "exists" (the
    # calendar has it already: only one with a date can tell) or None; draft = the 日程 it would make, what the user checks
    # before adding it (one without a date: on the day advised or today, undated, the user picks the day)
    ids = {h["id"] for h in have}
    for a in out["actions"]:
        sched = action_schedule(a)
        a["on_calendar"] = ("added" if a.get("schedule_id") in ids else None if sched is None
                            else "exists" if any(same_schedule(h, sched) or (not sched["all_day"] and h["start_at"] == sched["start_at"])
                                                 for h in have) else None)
        a["draft"] = (sched or undated_schedule(a, now)) if a["on_calendar"] is None else None
    return out


# the 日程 type a to-do with a date becomes
ACTION_SCHEDULE_TYPES = {"test": "test", "attend": "interview"}


def action_schedule(a: dict) -> dict | None:
    """The 日程 a to-do with a due date makes (a deadline, or the test / interview itself), as schedules stores it; None without a date."""
    due = a.get("due")
    if not due:
        return None
    all_day = len(due) <= 10
    kind = ACTION_SCHEDULE_TYPES.get(a["kind"], "deadline")
    if kind == "interview" and any(w in a["title"] for w in ("説明会", "说明会", "セミナー", "briefing")):
        kind = "briefing"
    if kind == "test" and any(w in a["title"] for w in ("適性", "适性", "SPI", "玉手箱")):
        kind = "aptitude"
    return {"type": kind, "title": a["title"],
            "start_at": f"{due[:10]}T00:00:00" if all_day else f"{due[:16]}:00", "end_at": None, "all_day": all_day,
            "due": a["kind"] != "attend",  # the time of the interview itself, otherwise what it has to be done by
            "location": "", "url": a.get("url") or "", "note": a.get("detail") or ""}


def undated_schedule(a: dict, now: datetime) -> dict:
    """The 日程 a to-do without a due date is offered as: a 截止 on the day the company advises (advised), else today;
    undated tells the page the day is only a guess for the user to set."""
    day = a.get("advised") or now.date().isoformat()
    return {**action_schedule({**a, "due": day[:10]}), "undated": True}


def stored_action(a: dict) -> dict:
    """created_at = when the to-do first came up: the time it has to be handled in counts from it (the page's countdown)."""
    return {**{k: v for k, v in a.items() if k not in ("on_calendar", "draft")}, "created_at": a.get("created_at") or now_iso()}


def stored_schedule(c: dict) -> dict:
    """created_at = when the 日程 was first found: the page's date bar runs from it to the 日程."""
    return {**{k: v for k, v in c.items() if k not in ("duplicate", "done")}, "created_at": c.get("created_at") or now_iso()}


def stored(analysis: dict) -> dict:
    """An analysis as it is saved: without what get_analysis works out when it reads (created_at, the duplicate flags)."""
    mypage = analysis.get("mypage")
    return {**{k: v for k, v in analysis.items() if k != "created_at"}, "schedules": [stored_schedule(c) for c in analysis["schedules"]],
            "actions": [stored_action(a) for a in analysis["actions"]],
            "mypage": {k: v for k, v in mypage.items() if k != "differs"} if mypage else None}


def check_offer(db: sqlite3.Connection, offer_id: int) -> sqlite3.Row:
    offer = db.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
    if offer is None:
        raise HTTPException(404, detail={"code": "errors.offer_not_found"})
    return offer


@router.get("/offers/{offer_id}/analysis")
def read_analysis(offer_id: int, db: sqlite3.Connection = Depends(get_db)):
    """The saved AI 分析 of this company's messages and mails, or null when there is none yet (keys: see the module docstring,
    plus created_at and confirmed_at)."""
    check_offer(db, offer_id)
    return get_analysis(db, offer_id)


_busy: set[int] = set()  # companies being analyzed right now (by a request or by analyze_all)
_busy_lock = threading.Lock()


@contextmanager
def claimed(offer_id: int):
    """One analysis of a company at a time: a second one would read the same new mails again."""
    with _busy_lock:
        if offer_id in _busy:
            raise HTTPException(409, detail={"code": "analyze.running"})
        _busy.add(offer_id)
    try:
        yield
    finally:
        with _busy_lock:
            _busy.discard(offer_id)


def set_mypage(db: sqlite3.Connection, offer_id: int, changes: dict[str, str]) -> None:
    """Writes fields of the 会社マイページ card (url / account / password -> value); not committed."""
    if changes:
        db.execute(f"UPDATE offers SET {', '.join(f'mypage_{k} = ?' for k in changes)}, updated_at = ? WHERE id = ?",
                   (*changes.values(), now_iso(), offer_id))


def save_analysis(db: sqlite3.Connection, offer_id: int, content: dict) -> None:
    """Saves a new analysis. What the user did on the saved one while the AI was answering (已确认, a 日程 added or ignored)
    is taken over by id, so it is not undone by the analysis that started before it."""
    if current := get_analysis(db, offer_id):
        confirmed = {a["id"]: (a["confirmed_at"], a["ignored_at"], a.get("schedule_id")) for a in current["actions"]}
        decided = {c["id"]: (c["state"], c["schedule_id"], c.get("done_at")) for c in current["schedules"]}
        for a in content["actions"] + [r["item"] for r in content["resolved"] if r["type"] == "action"]:
            if a["id"] in confirmed:
                a["confirmed_at"], a["ignored_at"], a["schedule_id"] = confirmed[a["id"]]
        for c in content["schedules"]:
            if c["id"] in decided:
                c["state"], c["schedule_id"], c["done_at"] = decided[c["id"]]
        content["waiting_confirmed"] = {w: at for w, at in current["waiting_confirmed"].items() if w in content["waiting"]}
        content["waiting_ignored"] = {w: at for w, at in current["waiting_ignored"].items() if w in content["waiting_confirmed"]}
    content["actions"] = [stored_action(a) for a in content["actions"]]
    content["schedules"] = [stored_schedule(c) for c in content["schedules"]]
    db.execute("INSERT OR REPLACE INTO message_analyses (offer_id, result, created_at, confirmed_at) VALUES (?, ?, ?, NULL)",
               (offer_id, json.dumps(content, ensure_ascii=False), now_iso()))
    db.commit()


@router.post("/offers/{offer_id}/analyze")
def analyze(offer_id: int, full: bool = False, db: sqlite3.Connection = Depends(get_db), lang: str = Depends(get_lang)):
    """AI reads what is new in this company's messages and mails (one DeepSeek call; none when nothing is new), updates the saved
    analysis of the company and returns it like GET .../analysis. full=true reads everything again and replaces it. Nothing is sent anywhere."""
    offer = check_offer(db, offer_id)
    with claimed(offer_id):
        content = analyze_offer(db, offer, lang, full)
        if content is not None:
            save_analysis(db, offer_id, content)
    return get_analysis(db, offer_id)


def write_analysis(db: sqlite3.Connection, offer_id: int, analysis: dict) -> None:
    """Writes an analysis back as read (what an older one lacked is kept from now on); the row's own confirmed_at is retired."""
    db.execute("UPDATE message_analyses SET result = ?, confirmed_at = NULL WHERE offer_id = ?", (json.dumps(stored(analysis), ensure_ascii=False), offer_id))
    db.commit()


def set_confirmed(db: sqlite3.Connection, offer_id: int, action_id: str, at: str | None, ignored: bool = False) -> dict:
    """Sets (or, with None, clears) the 已确认 time of one to-do and returns the analysis. ignored = 忽略: the user will not
    do it, it is closed like a confirmed one (so whatever leaves the confirmed to-dos out leaves it out too) and ignored_at
    tells it apart. The saved result is written back as read, so what an older analysis lacked (ids, the confirmation of
    the whole) is kept from now on; its row's own confirmed_at is retired."""
    analysis = get_analysis(db, offer_id)
    if analysis is None:
        raise HTTPException(404, detail={"code": "analyze.not_found"})
    action = next((a for a in analysis["actions"] if a["id"] == action_id), None)
    if action is None:
        raise HTTPException(404, detail={"code": "analyze.action_not_found"})
    action["confirmed_at"] = at  # the to-do only: a 日程 it was put on the calendar as stays as it is
    action["ignored_at"] = at if ignored else None
    write_analysis(db, offer_id, analysis)
    return get_analysis(db, offer_id)


SCHEDULED_CONFIRMED = "todos_scheduled_confirmed"  # settings key: confirm_scheduled has run


def confirm_scheduled(db: sqlite3.Connection) -> None:
    """Once: the to-dos put on the 日程 tab before that confirmed them (schedule_action) are 已确认 now, their 日程 left as
    they are. Only once, so one the user takes back later stays open."""
    if db.execute("SELECT 1 FROM settings WHERE key = ?", (SCHEDULED_CONFIRMED,)).fetchone():
        return
    for r in db.execute("SELECT offer_id FROM message_analyses").fetchall():
        analysis = get_analysis(db, r["offer_id"])
        added = [a for a in analysis["actions"] if a["on_calendar"] == "added" and not a["confirmed_at"]]
        for a in added:
            a["confirmed_at"] = now_iso()
        if added:
            write_analysis(db, r["offer_id"], analysis)
    save_settings(db, {SCHEDULED_CONFIRMED: True})
    db.commit()


def set_schedule_done(db: sqlite3.Connection, schedule_id: int, done: bool) -> None:
    """Ticks (or unticks) a 日程 of the 日程 tab as done; the caller commits."""
    if db.execute("UPDATE schedules SET done = ?, updated_at = ? WHERE id = ? AND done != ?",
                  (int(done), now_iso(), schedule_id, int(done))).rowcount:
        schedules_changed()


@router.post("/offers/{offer_id}/analysis/actions/{action_id}/confirm")
def confirm_action(offer_id: int, action_id: str, db: sqlite3.Connection = Depends(get_db)):
    """已确认: the user has done this to-do; the page folds its card (the 日程 it was put on the calendar as is not touched).
    Returns the analysis. A new analysis keeps it for a to-do it lists again."""
    return set_confirmed(db, offer_id, action_id, now_iso())


@router.delete("/offers/{offer_id}/analysis/actions/{action_id}/confirm")
def unconfirm_action(offer_id: int, action_id: str, db: sqlite3.Connection = Depends(get_db)):
    """Takes the 已确认 of a to-do back (its card opens again). Returns the analysis."""
    return set_confirmed(db, offer_id, action_id, None)


@router.post("/offers/{offer_id}/analysis/actions/{action_id}/ignore")
def ignore_action(offer_id: int, action_id: str, db: sqlite3.Connection = Depends(get_db)):
    """忽略: the user will not do this to-do (the AI read too much into it, it does not apply); it waits folded under 已忽略.
    Taken back like a confirmation (DELETE .../confirm). A new analysis keeps it for a to-do it lists again."""
    return set_confirmed(db, offer_id, action_id, now_iso(), ignored=True)


@router.post("/offers/{offer_id}/analysis/resolved/{item_id}/restore")
def restore_resolved(offer_id: int, item_id: str, db: sqlite3.Connection = Depends(get_db)):
    """恢复: the AI was wrong about a to-do or 日程 it resolved: it goes back to the list it came from (the run that resolved it
    is marked, for the evaluation). Not while an analysis of the company runs: it would undo it. Returns the analysis."""
    check_offer(db, offer_id)
    with claimed(offer_id):
        analysis = get_analysis(db, offer_id)
        entry = next((r for r in analysis["resolved"] if r["id"] == item_id), None) if analysis else None
        if entry is None:
            raise HTTPException(404, detail={"code": "analyze.resolved_not_found"})
        analysis["resolved"].remove(entry)
        item = entry["item"]
        log_restored(db, offer_id, entry)
        if entry["type"] == "action":
            if not any(same_action(a, item) for a in analysis["actions"]):  # a later run may have listed it again
                analysis["actions"].append(item)
        elif not any(same_schedule(c, item) for c in analysis["schedules"]):
            analysis["schedules"] = sorted([*analysis["schedules"], item], key=lambda c: c["start_at"])
        write_analysis(db, offer_id, analysis)
    return get_analysis(db, offer_id)


@router.post("/offers/{offer_id}/analysis/mypage/apply")
def apply_mypage(offer_id: int, fields: list[str] | None = Body(None, embed=True), db: sqlite3.Connection = Depends(get_db)):
    """填入: the マイページ login the analysis found goes into the 会社マイページ card, as the user confirmed it on the AI 分析
    page: the given fields (url / account / password), all it found without; the others stay. Returns the analysis."""
    analysis = get_analysis(db, offer_id)
    if analysis is None or not analysis.get("mypage"):
        raise HTTPException(404, detail={"code": "analyze.not_found"})
    found = analysis["mypage"]
    set_mypage(db, offer_id, {k: found[k] for k in MYPAGE_FIELDS if found[k] and (fields is None or k in fields)})
    db.commit()
    return get_analysis(db, offer_id)


@router.post("/offers/{offer_id}/analysis/waiting/confirm")
def confirm_waiting(offer_id: int, text: str = Body(..., max_length=300), confirmed: bool = Body(True),
                    ignored: bool = Body(False), db: sqlite3.Connection = Depends(get_db)):
    """已确认 of one 等对方 line (given by its text), with ignored true its 忽略, or with confirmed false taking either back.
    Returns the analysis."""
    analysis = get_analysis(db, offer_id)
    if analysis is None:
        raise HTTPException(404, detail={"code": "analyze.not_found"})
    if text not in analysis["waiting"]:
        raise HTTPException(404, detail={"code": "analyze.waiting_not_found"})
    analysis["waiting_ignored"].pop(text, None)
    if confirmed:
        analysis["waiting_confirmed"][text] = now_iso()
        if ignored:
            analysis["waiting_ignored"][text] = analysis["waiting_confirmed"][text]
    else:
        analysis["waiting_confirmed"].pop(text, None)
    write_analysis(db, offer_id, analysis)
    return get_analysis(db, offer_id)


def decide_schedule(db: sqlite3.Connection, offer_id: int, schedule_id: str, op: str, edited: ScheduleIn | None = None) -> dict:
    """What the user does with a 日程 the analysis found: add it to the 日程 tab (as the user corrected it, when edited is
    given), ignore it, or take the ignoring back. Returns the analysis."""
    analysis = get_analysis(db, offer_id)
    if analysis is None:
        raise HTTPException(404, detail={"code": "analyze.not_found"})
    c = next((c for c in analysis["schedules"] if c["id"] == schedule_id), None)
    if c is None:
        raise HTTPException(404, detail={"code": "analyze.schedule_not_found"})
    if op == "add" and c["state"] != "added":
        c["schedule_id"] = insert_schedule(db, offer_id, edited or ScheduleIn(**{k: c[k] for k in SCHEDULE_KEYS if k in c}))
        c["state"] = "added"
    elif op == "ignore" and c["state"] is None:
        c["state"] = "ignored"
    elif op == "restore" and c["state"] == "ignored":
        c["state"] = None
    elif op in ("done", "undone"):
        c["done_at"] = now_iso() if op == "done" else None
        if c["state"] == "added" and c["schedule_id"]:  # the 日程 on the 日程 tab is ticked with it
            set_schedule_done(db, c["schedule_id"], op == "done")
    write_analysis(db, offer_id, analysis)  # commits, the new 日程 with it
    return get_analysis(db, offer_id)


@router.post("/offers/{offer_id}/analysis/actions/{action_id}/schedule")
def schedule_action(offer_id: int, action_id: str, edited: ScheduleIn | None = Body(None),
                    db: sqlite3.Connection = Depends(get_db)):
    """Puts a to-do on the 日程 tab (a deadline, or the test / interview at that time; the body = the 日程 as the user
    checked and corrected it, its draft otherwise: a to-do without a date needs the body, whose day the user picked);
    schedule_id = the new 日程. The to-do is 已确认 with it (its 日程 reminds of it from now on).
    Returns the analysis."""
    analysis = get_analysis(db, offer_id)
    if analysis is None:
        raise HTTPException(404, detail={"code": "analyze.not_found"})
    action = next((a for a in analysis["actions"] if a["id"] == action_id), None)
    if action is None:
        raise HTTPException(404, detail={"code": "analyze.action_not_found"})
    sched = action_schedule(action)
    if sched is None and edited is None:
        raise HTTPException(400, detail={"code": "analyze.action_no_due"})
    if action["on_calendar"] is None:
        if edited is None:
            sched["note"] = sched["note"][:5000]
        action["schedule_id"] = insert_schedule(db, offer_id, edited or ScheduleIn(**{k: sched[k] for k in SCHEDULE_KEYS}))
        action["confirmed_at"] = action.get("confirmed_at") or now_iso()
    write_analysis(db, offer_id, analysis)  # commits, the new 日程 with it
    return get_analysis(db, offer_id)


@router.post("/offers/{offer_id}/analysis/schedules/{schedule_id}/add")
def add_schedule(offer_id: int, schedule_id: str, edited: ScheduleIn | None = Body(None),
                 db: sqlite3.Connection = Depends(get_db)):
    """Puts a 日程 the analysis found on the 日程 tab (state "added", schedule_id = the new 日程); the body = the 日程 as the
    user checked and corrected it. Returns the analysis."""
    return decide_schedule(db, offer_id, schedule_id, "add", edited)


@router.post("/offers/{offer_id}/analysis/schedules/{schedule_id}/ignore")
def ignore_schedule(offer_id: int, schedule_id: str, db: sqlite3.Connection = Depends(get_db)):
    """The user does not want this 日程 (state "ignored"). Returns the analysis."""
    return decide_schedule(db, offer_id, schedule_id, "ignore")


@router.delete("/offers/{offer_id}/analysis/schedules/{schedule_id}/ignore")
def restore_schedule(offer_id: int, schedule_id: str, db: sqlite3.Connection = Depends(get_db)):
    """Takes the ignoring of a 日程 back. Returns the analysis."""
    return decide_schedule(db, offer_id, schedule_id, "restore")


@router.post("/offers/{offer_id}/analysis/schedules/{schedule_id}/done")
def done_schedule(offer_id: int, schedule_id: str, db: sqlite3.Connection = Depends(get_db)):
    """已完成 of a 日程 the analysis found (one on the 日程 tab is ticked done there too). Returns the analysis."""
    return decide_schedule(db, offer_id, schedule_id, "done")


@router.delete("/offers/{offer_id}/analysis/schedules/{schedule_id}/done")
def undone_schedule(offer_id: int, schedule_id: str, db: sqlite3.Connection = Depends(get_db)):
    """Takes the 已完成 of a 日程 back. Returns the analysis."""
    return decide_schedule(db, offer_id, schedule_id, "undone")


# ---------- to-dos from a 视频分析 ----------

def empty_analysis(lang: str) -> dict:
    """An analysis that has read nothing yet: what a 视频分析 adds its to-dos to when the company has none."""
    return {"summary": "", "actions": [], "schedules": [], "waiting": [], "analyzed": {s: [] for s in SOURCES}, "lang": lang}


def media_action(item: dict, image_id: int) -> dict | None:
    """One to-do of a 视频分析 (media.summarize), as a to-do of the company (source "media", ref_id = the file)."""
    title = str(item.get("title") or "").strip()[:120]
    if not title:
        return None
    due = read_when(item.get("due")) if item.get("due") else None
    date_only = due is not None and len(str(item["due"]).strip()) <= 10
    return {
        "id": secrets.token_hex(4),
        "title": title,
        "detail": str(item.get("detail") or "").strip()[:800],
        "kind": item.get("kind") if item.get("kind") in KINDS else "other",
        "priority": item.get("priority") if item.get("priority") in PRIORITIES else "medium",
        "due": None if due is None else due.date().isoformat() if date_only else due.isoformat(timespec="minutes"),
        "source": "media",
        "ref_id": image_id,
        "url": "",
        "contact": str(item.get("contact") or "").strip()[:320],
        "confirmed_at": None,
    }


def add_media_actions(offer_id: int, image_id: int, items: list[dict], lang: str, wait: float = 120) -> int:
    """Puts what a video says the user has to do (e.g. 「选考を希望する場合は別途メールで連絡」) among the company's to-dos.
    The open ones an earlier run of the same file added are replaced; one the user confirmed stays and is not added again.
    Waits for an analysis of the company that is under way (it would overwrite the to-dos). Returns how many were added."""
    import time

    deadline = time.monotonic() + wait
    while True:
        try:
            with claimed(offer_id):
                db = connect()
                try:
                    current = get_analysis(db, offer_id)
                    analysis = current or empty_analysis(lang)
                    mine = [a for a in analysis["actions"] if a["source"] == "media" and a["ref_id"] == image_id]
                    confirmed = [a for a in mine if a["confirmed_at"]]
                    new = [a for a in (media_action(i, image_id) for i in items if isinstance(i, dict)) if a]
                    new = [a for a in new if not any(same_action(c, a) for c in confirmed)]
                    analysis["actions"] = [a for a in analysis["actions"] if a not in mine or a["confirmed_at"]] + new
                    if current is None:
                        if not new:
                            return 0
                        db.execute("INSERT OR REPLACE INTO message_analyses (offer_id, result, created_at, confirmed_at) VALUES (?, ?, ?, NULL)",
                                   (offer_id, json.dumps(analysis, ensure_ascii=False), now_iso()))
                        db.commit()
                    else:
                        write_analysis(db, offer_id, analysis)
                    return len(new)
                finally:
                    db.close()
        except HTTPException as e:
            if e.detail.get("code") != "analyze.running" or time.monotonic() > deadline:
                raise
            time.sleep(1)


def find_action(db: sqlite3.Connection, offer_id: int, action_id: str) -> dict | None:
    analysis = get_analysis(db, offer_id)
    return next((a for a in analysis["actions"] if a["id"] == action_id), None) if analysis else None


# ---------- the analysis of every company ----------

class AnalyzeAll:
    """Background run: the incremental analysis of every company that has messages or mails not read yet, a few at a time.
    Stopping lets the ones under way finish and drops the rest; what was read stays read."""

    WORKERS = 3

    def __init__(self):
        self._lock = threading.Lock()
        self._cancel = threading.Event()
        self._state = self._idle()

    @staticmethod
    def _idle() -> dict:
        return {"state": "idle", "total": 0, "done": 0, "updated": 0, "failed": [], "running": [], "done_ids": [],
                "started_at": None, "finished_at": None}

    def snapshot(self, db: sqlite3.Connection) -> dict:
        """The run's state plus what is still unread right now (pending: companies, messages, mails)."""
        with self._lock:
            state = {k: list(v) if isinstance(v, list) else v for k, v in self._state.items()}
        pending = pending_offers(db)
        return {**state, "pending": {"offers": len(pending), "messages": sum(len(n["message"]) for _, _, n in pending),
                                     "mails": sum(len(n["mail"]) for _, _, n in pending)}}

    def start(self, db: sqlite3.Connection, lang: str) -> bool:
        with self._lock:
            if self._state["state"] == "running":
                return False
            targets = [(offer_id, company) for offer_id, company, _ in pending_offers(db)]
            self._cancel.clear()
            self._state = {**self._idle(), "state": "running" if targets else "done", "total": len(targets),
                           "started_at": now_iso(), "finished_at": None if targets else now_iso()}
        if targets:
            threading.Thread(target=self._run, args=(targets, lang), daemon=True).start()
        return True

    def cancel(self) -> None:
        self._cancel.set()  # companies not started yet are dropped

    def _run(self, targets: list[tuple[int, str]], lang: str) -> None:
        with ThreadPoolExecutor(self.WORKERS) as pool:
            list(pool.map(lambda t: self._one(t[0], t[1], lang), targets))
        with self._lock:
            stopped = self._cancel.is_set() and self._state["done"] < self._state["total"]
            self._state.update(state="cancelled" if stopped else "done", running=[], finished_at=now_iso())

    def _one(self, offer_id: int, company: str, lang: str) -> None:
        if self._cancel.is_set():
            return
        with self._lock:
            self._state["running"].append({"id": offer_id, "company": company})
        failure, updated = None, False
        db = connect()
        try:
            offer = check_offer(db, offer_id)
            with claimed(offer_id):
                content = analyze_offer(db, offer, lang)
                if content is not None:
                    save_analysis(db, offer_id, content)
                    updated = True
        except HTTPException as e:
            if e.detail["code"] != "analyze.running":  # the user is analyzing this company right now: nothing failed
                failure = {"code": e.detail["code"], "params": e.detail.get("params", {})}
        except Exception as e:  # noqa: BLE001  one company failing must not stop the others
            failure = {"code": "analyze.failed", "params": {"error": str(e)}}
        finally:
            db.close()
        with self._lock:
            s = self._state
            s["running"] = [r for r in s["running"] if r["id"] != offer_id]
            s["done"] += 1
            if failure:
                s["failed"].append({"offer_id": offer_id, "company": company, **failure})
            elif updated:
                s["updated"] += 1
                s["done_ids"].append(offer_id)


analyze_all = AnalyzeAll()


@router.get("/analyze/all")
def analyze_all_status(db: sqlite3.Connection = Depends(get_db)):
    """{state: idle | running | done | cancelled, total, done, updated, failed: [{offer_id, company, code, params}],
    running: [{id, company}], done_ids, pending: {offers, messages, mails}, started_at, finished_at} of the last run of the
    analysis of every company; pending is what is unread now (what a run would read)."""
    return analyze_all.snapshot(db)


@router.post("/analyze/all", status_code=202)
def analyze_all_start(db: sqlite3.Connection = Depends(get_db), lang: str = Depends(get_lang)):
    """Reads what is new in every company's messages and mails, a company after the other (see AnalyzeAll)."""
    if not analyze_all.start(db, lang):
        raise HTTPException(409, detail={"code": "analyze.all_running"})
    return analyze_all.snapshot(db)


@router.delete("/analyze/all")
def analyze_all_cancel(db: sqlite3.Connection = Depends(get_db)):
    analyze_all.cancel()
    return analyze_all.snapshot(db)
