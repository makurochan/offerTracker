"""回复: an AI draft for a mail / message of a company, and the queue that sends the replies the user confirmed.

A reply goes out at once or at a set time. A mail is sent through Gmail SMTP (the login of the 邮件 page); a message is typed
into the company's chat on OfferBox / TechOffer by Chrome (sync/send_message.py). A background thread sends what is due, also
what became due while the app was closed. A send is never repeated by itself: one that was cut off or could not be confirmed is
marked failed, because it may have gone out already.
"""
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import traceback
import uuid
from datetime import date, datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response

from .database import DATA_DIR, DB_PATH, add_coded_event, connect, get_db, get_settings, now_iso
from .gmail_sync import kick as gmail_kick
from .mail import (ATTACH_LIMIT, OUTBOX_VIEWS, address_list, check_size, decode_files, fetch_mail, original_files, require_login,
                   send_and_store)
from .mail_reply import draft_of, entries, fmt, from_name, signature_block, with_headers
from .mail_style import example_part, learn_soon, record_sample, style_prompt
from .mailbox import MailError
from .analyze import analyze_offer, claimed, find_action, get_analysis, save_analysis, set_confirmed
from .research import ResearchError, _chat, model_name
from .i18n import get_lang, output_rule
from .offer_chat import offer_brief
from .schedules import NOTE_LANG, unavailable_lines
from .schemas import OutboxDraftIn, OutboxIn, ReplyAskIn, ReplyDraftIn
from .sync import JOBS
from .sync.base import BACKEND_DIR, EXIT_GRACE, RUNNING, SENT_PREFIX, claim_profile, get_login, release_profile, stop_tree

router = APIRouter(prefix="/api")

TICK = 15  # seconds between looks at the queue
NOW_GRACE = 45  # a reply set for less than this far ahead goes out at once
SEND_TIMEOUT = 20 * 60  # seconds a Chrome send may take, a hand login included
SENDER_MODULE = "app.sync.send_message"
SITE_ACTIONS = ("approve", "decline", "cancel")  # outbox kinds that answer the offer itself on its site (site_action.py)
CONTEXT_ITEMS = 6  # earlier mails / messages shown to the model, the one answered included
OTHER_ITEMS = 4  # the newest items of the other channel (messages for a mail, mails for a message): one thing is often said in both
OTHER_CHARS = 1200
ITEM_CHARS = 3000
ANALYZE_WAIT = 5 * 60  # seconds the AI 分析 after a send waits for one of the company that is under way
# <outbox id>/<file id>: the attachments of a reply until it went out. Beside the database, as images/ and logos/: the outbox ids
# are those of that database, so another one (OFFER_DB) must not share the folder (without OFFER_DB it is DATA_DIR/outbox_files)
FILES_DIR = DB_PATH.parent / "outbox_files"
_stop = threading.Event()
_thread: threading.Thread | None = None


class SendError(Exception):
    """A send that did not happen (or could not be confirmed); code + params are translated by the page."""

    def __init__(self, code: str, **params):
        super().__init__(code)
        self.code = code
        self.params = params


class Busy(Exception):
    """The site's Chrome profile is in use (a sync or another reply): the reply stays waiting and is tried again."""


# ---------- the draft ----------

REPLY_PROMPT = """你是求职者的代笔助手。求职者要回复公司「{company}」发来的{what}，请写出可以直接发出的回复正文。
规则：
- 语言与对方来信一致；对方用日语时，写自然、礼貌的日语就活商务文体（です・ます体、敬語）。
- {form}
- 只回应对方来信要求的事项，简洁，不要长篇客套。对方通知了日程（日期、时间、会议方式、需要提交的材料）时，复述一遍并明确确认。
- 「求职者」一行里登记的姓名、学校、学部・学科、联系方式是真实信息，署名和自我介绍直接使用，不要改写、不要用占位。
- 不要编造求职者没有提供的事实：能出席的日期、联系方式、经历、志望理由等。必须由求职者自己决定、而「求职者的指示」里又没写的内容，用「〇〇」占位，让求职者发送前自己填；可以直接确认的（收到、会出席对方已确定的日程）不要占位。
- 不要写主题行，不要使用 Markdown。
只输出一个 JSON 对象：{{"body": "回复正文"}}"""
MAIL_FORM = ("这是邮件：开头写宛名（用对方来信署名里的公司和部署，不确定就写「{company} ご担当者様」），接着「お世話になっております。{name}です。」，"
             "结尾「何卒よろしくお願い申し上げます。」，最后附署名（姓名、学校、学部・学科，按「求职者」一行里登记的原文写；有联系方式时一并附上）。")
MESSAGE_FORM = "这是招聘平台的站内消息：不要主题、不要长署名；开头一句简短问候（如「お世話になっております。{name}です。」），然后是正文，末尾「よろしくお願いいたします。」即可。"
COMPOSE_PROMPT = """你是求职者的代笔助手。求职者要主动给公司「{company}」发一封新的{what}（不是回复某一封来信），请写出可以直接发出的正文{subject_rule}。
规则：
- 有「这封要办的待办」时，围绕这件事写（如视频 / 说明会里对方说「希望参加选考请另行邮件联系」，就写表达参加选考意愿、询问后续选考步骤的邮件，可提及在哪个说明会 / 视频里得知）；「求职者的指示」另有要求时一并体现。
- 按「求职者的指示」写；既没有指示也没有待办时，根据往来和 AI 分析判断此刻最该联系对方的事（如确认进度、提交材料、询问日程、致谢），只写这一件事。
- 语言与此前往来一致；往来是日语或没有往来时，写自然、礼貌的日语就活商务文体（です・ます体、敬語）。
- {form}
- 简洁，不要长篇客套。「求职者」一行里登记的姓名、学校、学部・学科、联系方式是真实信息，直接使用。
- 不要编造求职者没有提供的事实：能出席的日期、联系方式、经历、志望理由等；必须由求职者自己决定、而指示里又没写的内容，用「〇〇」占位。
- 不要使用 Markdown{no_subject}。
只输出一个 JSON 对象：{json_shape}"""
REVISE_PROMPT = """你是求职者的代笔助手。下面是求职者准备发给公司「{company}」的{what}回复草稿，草稿可能已经被求职者亲手改过。请按「修改要求」修改它。
规则：
- 只改修改要求涉及的地方，其余句子原样保留（尤其是求职者亲手改过的内容、署名、日期和数字），不要顺手润色别处。
- 修改要求和往来内容冲突时以修改要求为准；但不要编造求职者没有提供的事实，必须由求职者自己决定的内容用「〇〇」占位。
- 语言和文体与原稿一致（日语保持です・ます体、敬語），{form_hint}
- 不要写主题行，不要使用 Markdown。
只输出一个 JSON 对象：{{"body": "修改后的完整回复正文"}}"""
REVISE_PART_PROMPT = """你是求职者的代笔助手。下面是求职者准备发给公司「{company}」的{what}回复草稿，求职者选中了其中一段，要按「修改要求」只改写这一段。
规则：
- 只输出替换「选中的部分」的新文字，它要能原样放回草稿的同一位置，与前后文衔接自然（保留原来的换行习惯）；不要输出草稿的其他部分。
- 不要编造求职者没有提供的事实；必须由求职者自己决定的内容用「〇〇」占位。
- 语言和文体与原稿一致（日语保持です・ます体、敬語）；不要使用 Markdown。
只输出一个 JSON 对象：{{"text": "替换选中部分的新文字"}}"""
ASK_PROMPT = """你是一名熟悉日本求职和商务日语的求职顾问。求职者正在给公司「{company}」写{what}，写的过程中向你提问：措辞和敬语是否得体、日期是星期几、要不要提某件事、对方来信是什么意思、该怎么回应等。
系统消息的最后有这家公司的资料、写这封{what}用的往来和求职者的情况，以及求职者现在的草稿。
回答求职者的问题：
- 直接、简短地回答问题；需要举例措辞时，给出可以直接放进草稿的自然日语句子。
- 不要重写整份草稿（要改草稿时求职者会用「让 AI 微调草稿」），除非求职者明确要求。
- 发现草稿里有日期、星期、敬语或事实上的错误时，顺带指出。
- 资料里没有的信息直接说没有，不要编造日期、联系人或公司情况。
- 用 Markdown 排版，不要写来源编号；用{note_lang}回答，日语例句保留日语。
只输出一个 JSON 对象：{{"text": "回答（Markdown）"}}"""
ASK_TURNS = 12  # earlier questions and answers of the dialog sent along

MAIL_HINT = "保留宛名、开头问候、结尾敬语和署名的格式。"
MESSAGE_HINT = "保持站内消息的简短格式。"
QUOTE_START = re.compile(r"^\s*(-{2,}\s*(original message|元のメッセージ|forwarded message)|on .{5,100} wrote:"
                         r"|.{0,100}(wrote|書きました|写道|のメッセージ)\s*[:：]\s*$|\d{4}年\d{1,2}月\d{1,2}日.{0,100}<[^<>\s]+@[^<>\s]+>\s*[:：]\s*$"
                         r"|_{10,}\s*$)", re.I)


def own_text(body: str) -> str:
    """A mail without what it quotes (lines starting with > and everything under an "On … wrote:" line)."""
    out = []
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        if out and QUOTE_START.match(line):
            break
        if not line.lstrip().startswith(">"):
            out.append(line)
    return "\n".join(out).strip()


# what a reply is signed with, from the 基本情報 of the エントリーシート: item -> key of the built-in question (es_standard.py)
PROFILE_KEYS = {"name": "/氏名", "university": "/学校名", "faculty": "/学部・学科", "phone": "/携帯電話番号", "email": "/メールアドレス"}
SIGN_ITEMS = ("name", "university", "faculty")  # what the signature needs; the draft says which of them are not filled in


def applicant(db: sqlite3.Connection, offer_id: int) -> dict:
    """Who is writing, from the 基本情報 of the エントリーシート. Answers belong to a version, but the person is the same in
    all of them: each item comes from the version tied to this company when it has an answer there, else from the newest
    answer of any version. Every item is there, '' when nothing was written."""
    rows = db.execute(
        "SELECT q.std, TRIM(a.text) AS text FROM es_answers a"
        " JOIN es_questions q ON q.id = a.question_id JOIN es_versions v ON v.id = a.version_id"
        f" WHERE q.std IN ({','.join('?' * len(PROFILE_KEYS))}) AND TRIM(a.text) != ''"
        " ORDER BY COALESCE(v.offer_id = ?, 0) DESC, a.updated_at DESC",
        (*PROFILE_KEYS.values(), offer_id),
    ).fetchall()
    found: dict[str, str] = {}
    for r in rows:
        found.setdefault(r["std"], r["text"])
    me = {item: found.get(key, "") for item, key in PROFILE_KEYS.items()}
    # an エントリーシート of the first release kept name, school and contact on the sheet itself
    old = db.execute("SELECT name, university, faculty, contact FROM entry_sheets WHERE name != '' ORDER BY updated_at DESC, id DESC LIMIT 1").fetchone()
    for item in SIGN_ITEMS:
        me[item] = me[item] or (old[item] if old else "")
    me["contact"] = " / ".join(filter(None, [f"TEL {me['phone']}" if me["phone"] else "", f"メール {me['email']}" if me["email"] else ""])) \
        or (old["contact"] if old else "")
    return me


def check_message_site(offer) -> str:
    """The site a message of this offer can be answered on (its chat); 400 for an offer that did not come from one."""
    source = offer["external_source"]
    if source not in JOBS or not offer["external_id"]:
        raise HTTPException(400, detail={"code": "reply.message_unsupported"})
    return source


def thread_lines(db: sqlite3.Connection, offer_id: int, kind: str, ref_id: int | None, mine_addr: str) -> tuple[list[str], dict | None]:
    """The conversation up to the item that is answered, oldest first, and that item; without ref_id (a new mail / message)
    the newest items of the channel and no target."""
    if kind == "mail":
        if ref_id is None:
            target = None
            rows = db.execute("SELECT * FROM emails WHERE offer_id = ? AND excluded = 0 ORDER BY sent_at DESC, id DESC LIMIT ?",
                              (offer_id, CONTEXT_ITEMS)).fetchall()
        else:
            target = db.execute("SELECT * FROM emails WHERE id = ? AND offer_id = ?", (ref_id, offer_id)).fetchone()
            if target is None:
                raise HTTPException(404, detail={"code": "errors.mail_not_found"})
            rows = db.execute(
                "SELECT * FROM emails WHERE offer_id = ? AND (sent_at < ? OR (sent_at = ? AND id <= ?)) ORDER BY sent_at DESC, id DESC LIMIT ?",
                (offer_id, target["sent_at"], target["sent_at"], ref_id, CONTEXT_ITEMS)).fetchall()

        def who(r) -> str:
            return "求职者（我）" if r["sender_addr"] == mine_addr else f"对方 {r['sender_name']} <{r['sender_addr']}>".strip()

        def text(r) -> str:
            return f"主题：{r['subject']}\n{own_text(r['body'])[:ITEM_CHARS]}"
    else:
        if ref_id is None:
            target = None
            rows = db.execute("SELECT * FROM messages WHERE offer_id = ? ORDER BY sent_at DESC, id DESC LIMIT ?",
                              (offer_id, CONTEXT_ITEMS)).fetchall()
        else:
            target = db.execute("SELECT * FROM messages WHERE id = ? AND offer_id = ?", (ref_id, offer_id)).fetchone()
            if target is None:
                raise HTTPException(404, detail={"code": "errors.message_not_found"})
            rows = db.execute(
                "SELECT * FROM messages WHERE offer_id = ? AND (sent_at < ? OR (sent_at = ? AND id <= ?)) ORDER BY sent_at DESC, id DESC LIMIT ?",
                (offer_id, target["sent_at"], target["sent_at"], ref_id, CONTEXT_ITEMS)).fetchall()

        def who(r) -> str:
            return "求职者（我）" if r["direction"] == "out" else f"对方 {r['sender']}".strip()

        def text(r) -> str:
            return (r["body"] or "")[:ITEM_CHARS]
    rows = list(reversed(rows))
    if target is not None and not any(r["id"] == ref_id for r in rows):  # an item without a time sorts out of the query
        rows.append(target)
    return [f"【{(r['sent_at'] or '时间不详').replace('T', ' ')[:16]} · {who(r)}】\n{text(r)}" for r in rows], dict(target) if target else None


def other_channel(db: sqlite3.Connection, offer_id: int, kind: str, mine_addr: str) -> list[str]:
    """The newest items of the other channel, oldest first: a company often says the same thing on the site and by mail
    (a notice there, the details here), so the reply should know both."""
    if kind == "mail":
        rows = db.execute("SELECT * FROM messages WHERE offer_id = ? ORDER BY sent_at DESC, id DESC LIMIT ?", (offer_id, OTHER_ITEMS)).fetchall()
        return [f"【站内消息 · {(r['sent_at'] or '时间不详').replace('T', ' ')[:16]} · "
                f"{'求职者（我）' if r['direction'] == 'out' else ('对方 ' + (r['sender'] or '')).strip()}】\n{(r['body'] or '').strip()[:OTHER_CHARS]}"
                for r in reversed(rows)]
    rows = db.execute("SELECT * FROM emails WHERE offer_id = ? AND excluded = 0 ORDER BY sent_at DESC, id DESC LIMIT ?", (offer_id, OTHER_ITEMS)).fetchall()
    return [f"【邮件 · {(r['sent_at'] or '时间不详').replace('T', ' ')[:16]} · "
            f"{'求职者（我）' if mine_addr and r['sender_addr'] == mine_addr else ('对方 ' + (r['sender_name'] or r['sender_addr'] or '')).strip()}】\n"
            f"主题：{r['subject']}\n{own_text(r['body'])[:OTHER_CHARS]}"
            for r in reversed(rows)]


def analysis_lines(db: sqlite3.Connection, offer_id: int) -> list[str]:
    """What the saved AI 分析 of the company says is going on: where things stand, the open to-dos, what is awaited."""
    analysis = get_analysis(db, offer_id)
    if not analysis:
        return []
    lines = [f"AI 分析的概况：{analysis['summary']}"] if analysis.get("summary") else []
    actions = [a for a in analysis["actions"] if not a.get("confirmed_at")][:6]
    if actions:
        lines.append("求职者还要做的事：" + "；".join(a["title"] + (f"（{a['due']}）" if a["due"] else "") for a in actions))
    if analysis.get("waiting"):
        lines.append("在等对方的事：" + "；".join(analysis["waiting"]))
    return lines


ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NO_REPLY = re.compile(r"no-?reply|do-?not-?reply|mailer-daemon|postmaster|^notif|^info@.*(google|mynavi|rikunabi)", re.I)


def company_address(db: sqlite3.Connection, offer, mine: set[str]) -> str:
    """Where a new mail to the company goes: the address of its newest mail that is not mine (no no-reply sender), else the
    contact on file or an address the company's mails give. The user checks it before sending."""
    mine = {a.lower() for a in mine if a}
    for row in db.execute("SELECT sender_addr, reply_to FROM emails WHERE offer_id = ? AND excluded = 0 AND sent = 0 AND sender_addr != ''"
                          " ORDER BY sent_at DESC, id DESC LIMIT 30", (offer["id"],)):
        # where the company wants answers: its Reply-To, else the sender
        for addr in [a for _, a in entries(row["reply_to"])] + [row["sender_addr"]]:
            if addr.lower() not in mine and not NO_REPLY.search(addr):
                return addr
    texts = [offer["contact"] or ""] + [own_text(r["body"]) for r in db.execute(
        "SELECT body FROM emails WHERE offer_id = ? AND excluded = 0 ORDER BY sent_at DESC, id DESC LIMIT 10", (offer["id"],))]
    for text in texts:  # the contact on file, else an address the company's mails give to write to
        for addr in ADDRESS.findall(text):
            if addr.lower() not in mine and not NO_REPLY.search(addr):
                return addr
    return ""


def action_lines(db: sqlite3.Connection, offer_id: int, action: dict | None) -> list[str]:
    """The to-do the mail / message is about (关联待办); one from an AI 分析 of a video / picture brings what that file said."""
    if not action:
        return []
    lines = [f"这封要办的待办：{action['title']}" + (f"（截止 {action['due']}）" if action["due"] else "")
             + (f"：{action['detail']}" if action["detail"] else "")]
    if action["source"] == "media":
        row = db.execute("SELECT i.name, i.mime, a.result FROM media_analyses a JOIN offer_images i ON i.id = a.image_id WHERE a.image_id = ?",
                         (action["ref_id"],)).fetchone()
        if row and row["result"]:
            res = json.loads(row["result"])
            lines.append(f"这件待办出自{'图片' if row['mime'].startswith('image/') else '视频'}「{row['name'] or '-'}」" + (f"（{res['kind']}）" if res.get("kind") else "") + f"：{res.get('summary', '')}")
            lines += [f"- {p.get('title', '')}：{p.get('detail', '')}" for p in (res.get("points") or [])[:8]]
    return lines


def reply_context(db: sqlite3.Connection, offer, kind: str, ref_id: int | None, instruction: str, action: dict | None = None) -> dict:
    """Everything a draft or a revision is written from: who writes, what is on file, the conversation."""
    if kind == "mail":
        mine = require_login(db)["email"].lower()
    else:
        check_message_site(offer)
        mine = (get_login(db, "gmail").get("email") or "").strip().lower()
    lines, target = thread_lines(db, offer["id"], kind, ref_id, mine if kind == "mail" else "")
    me = applicant(db, offer["id"])
    upcoming = db.execute(
        "SELECT title, start_at, all_day, location FROM schedules WHERE offer_id = ? AND done = 0 AND start_at >= ? ORDER BY start_at LIMIT 5",
        (offer["id"], date.today().isoformat())).fetchall()
    profile = "；".join(f"{label}：{me[item] or '（未登记，署名处用「〇〇」占位）'}"
                       for label, item in (("姓名", "name"), ("学校", "university"), ("学部・学科", "faculty")))
    facts = [f"今天：{date.today().isoformat()}",
             f"公司：{offer['company']}" + (f"　职位：{offer['position']}" if offer["position"] else ""),
             f"求职者：{profile}" + (f"；联系方式：{me['contact']}" if me["contact"] else "")]
    if upcoming:
        facts.append("求职者已有的日程：\n" + "\n".join(
            f"- {r['start_at'][:10] if r['all_day'] else r['start_at'][:16].replace('T', ' ')} {r['title']}" + (f"（{r['location']}）" if r["location"] else "")
            for r in upcoming))
    if busy := unavailable_lines(db):
        facts.append("求职者不能参加的日子（这些天不要答应出席，也不要当作能出席的日期提出）：\n" + "\n".join(f"- {line}" for line in busy))
    facts += analysis_lines(db, offer["id"])
    facts += action_lines(db, offer["id"], action)
    if instruction:
        facts.append(f"求职者的指示（回复里要体现）：{instruction}")
    parts = ["\n".join(facts)]
    if examples := example_part(db, offer["id"], kind):
        parts.append(examples)
    if other := other_channel(db, offer["id"], kind, mine):
        parts.append(("同一家公司最近的站内消息" if kind == "mail" else "同一家公司最近的邮件") + "（仅供参考，旧→新）：\n\n" + "\n\n".join(other))
    if ref_id is not None:
        parts.append("往来（旧→新，最后一条是要回复的）：\n\n" + "\n\n".join(lines))
    else:
        parts.append(("此前的往来（旧→新，仅供参考，这次是主动新发）：\n\n" + "\n\n".join(lines)) if lines else "此前与对方在这个渠道还没有往来。")
    return {"mine": mine, "target": target, "me": me, "context": "\n\n".join(parts), "style": style_prompt(db)}


def ask(system: str, user: str, temperature: float) -> dict:
    try:
        return _chat([{"role": "system", "content": system}, {"role": "user", "content": user}], model_name(), temperature=temperature)
    except ResearchError as e:
        raise HTTPException(502, detail={"code": e.code, "params": e.params})


def revise(offer, kind: str, ctx: dict, current: str, selection: str, instruction: str) -> str:
    """The draft changed as the user asked: the whole of it, or only the part they selected (put back here, so the rest
    stays exactly as it was)."""
    what = ("邮件" if kind == "mail" else "站内消息") if ctx["target"] else ("新" + ("邮件" if kind == "mail" else "站内消息") + "（不是回复）")
    if selection and selection in current:
        system = REVISE_PART_PROMPT.format(company=offer["company"], what=what) + ctx["style"]
        user = "\n\n".join([ctx["context"], f"草稿全文：\n{current}", f"选中的部分：\n{selection}", f"修改要求：{instruction}"])
        text = str(ask(system, user, 0.3).get("text") or "").strip("\n")
        if not text.strip():
            raise HTTPException(502, detail={"code": "reply.empty_draft"})
        return current.replace(selection, text, 1)
    system = REVISE_PROMPT.format(company=offer["company"], what=what, form_hint=MAIL_HINT if kind == "mail" else MESSAGE_HINT) + ctx["style"]
    user = "\n\n".join([ctx["context"], f"当前草稿：\n{current}", f"修改要求：{instruction}"])
    body = str(ask(system, user, 0.3).get("body") or "").strip()
    if not body:
        raise HTTPException(502, detail={"code": "reply.empty_draft"})
    return body


def draft_reply(db: sqlite3.Connection, offer, payload: ReplyDraftIn) -> dict:
    """A new draft (from the conversation, and the user's points when given), or with current: that draft revised as
    instruction says (only selection when given)."""
    kind, instruction, current = payload.kind, payload.instruction.strip(), payload.current  # as is: selection is found in it
    if current.strip() and not instruction:
        raise HTTPException(422, detail={"code": "reply.empty_instruction"})
    action = find_action(db, offer["id"], payload.action_id) if payload.action_id else None
    if payload.action_id and action is None:
        raise HTTPException(404, detail={"code": "analyze.action_not_found"})
    ctx = reply_context(db, offer, kind, payload.ref_id, "" if current.strip() else instruction, action)
    me, mine, target = ctx["me"], ctx["mine"], ctx["target"]
    subject = ""
    # with a signature set (签名), Gmail puts it under the text: the AI leaves the signature out and it is added here
    signature = signature_block(db) if kind == "mail" and not current.strip() else ""
    no_sign = "\n- 不要写署名（姓名、学校、联系方式等）：发送时会自动附上求职者设置的签名。" if signature else ""
    if current.strip():
        body = revise(offer, kind, ctx, current, payload.selection, instruction)
    elif target is None:  # a new mail / message: the mail also gets a subject
        what = "邮件" if kind == "mail" else "站内消息"
        form = (MAIL_FORM if kind == "mail" else MESSAGE_FORM).format(company=offer["company"], name=me["name"] or "〇〇")
        system = COMPOSE_PROMPT.format(
            company=offer["company"], what=what, form=form.replace("用对方来信署名里的公司和部署", "用往来里对方署名的公司和部署"),
            subject_rule="和主题" if kind == "mail" else "",
            no_subject="" if kind == "mail" else "，不要写主题行",
            json_shape='{"subject": "邮件主题（简短，带上求职者姓名，如「〇〇の件（氏名）」的格式）", "body": "正文"}' if kind == "mail" else '{"body": "正文"}')
        result = ask(system + ctx["style"] + no_sign, ctx["context"], 0.4)
        body = str(result.get("body") or "").strip()
        subject = str(result.get("subject") or "").strip()
        if not body:
            raise HTTPException(502, detail={"code": "reply.empty_draft"})
    else:
        system = REPLY_PROMPT.format(
            company=offer["company"], what="邮件" if kind == "mail" else "站内消息",
            form=(MAIL_FORM if kind == "mail" else MESSAGE_FORM).format(company=offer["company"], name=me["name"] or "〇〇"))
        if not instruction:
            system += "\n- 求职者这次没有给出指示：根据往来判断对方要求求职者做什么，写出最合适的回复；需要求职者自己决定的内容（如选哪个日期）用「〇〇」占位。"
        body = str(ask(system + ctx["style"] + no_sign, ctx["context"], 0.4).get("body") or "").strip()
        if not body:
            raise HTTPException(502, detail={"code": "reply.empty_draft"})
    body += signature
    # the page points the user to the エントリーシート for these; a set signature stands in for them
    missing = [] if signature else [item for item in SIGN_ITEMS if not me[item]]
    if kind == "mail":
        if target:  # To / Cc / subject / quote as Gmail's 回复 makes them (Reply-To first; 全部回复 is offered when it adds people)
            info = draft_of(db, with_headers(db, fetch_mail(db, target["id"])), "reply")
            return {"kind": kind, **info, "body": body, "profile_missing": missing}
        to = (action or {}).get("contact") or company_address(db, offer, {mine, me["email"]})
        return {"kind": kind, "to": to, "cc": "", "from": fmt(from_name(db), mine), "subject": subject, "body": body,
                "reply_all": False, "quote": "", "attachments": [], "profile_missing": missing}
    return {"kind": kind, "to": "", "from": "", "subject": "", "body": body, "site": JOBS[offer["external_source"]].label,
            "profile_missing": missing}


def get_offer_row(db: sqlite3.Connection, offer_id: int):
    row = db.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "errors.offer_not_found"})
    return row


@router.post("/offers/{offer_id}/reply/draft")
def reply_draft(offer_id: int, payload: ReplyDraftIn, db: sqlite3.Connection = Depends(get_db)):
    """AI writes an answer to one mail / message, or revises the draft the page sends back (current + instruction, only
    selection when given); one AI call. Nothing is saved or sent: the page shows the draft for the user to edit and confirm,
    then queues it with POST /outbox."""
    return draft_reply(db, get_offer_row(db, offer_id), payload)


@router.post("/offers/{offer_id}/reply/ask")
def reply_ask(offer_id: int, payload: ReplyAskIn, db: sqlite3.Connection = Depends(get_db), lang: str = Depends(get_lang)):
    """询问 AI beside a draft: answers a question about the mail / message answered, the company or the draft, from
    what a draft is written from (reply_context) and everything the app knows of the company (offer_brief). Nothing is
    saved: the conversation lives in the dialog -> {text, model}."""
    offer = dict(get_offer_row(db, offer_id))
    action = find_action(db, offer_id, payload.action_id) if payload.action_id else None
    ctx = reply_context(db, offer, payload.kind, payload.ref_id, "", action)
    what = ("邮件" if payload.kind == "mail" else "站内消息") if ctx["target"] else ("新" + ("邮件" if payload.kind == "mail" else "站内消息"))
    system = ASK_PROMPT.format(company=offer["company"], what=what, note_lang=NOTE_LANG[lang]) + output_rule(lang)
    system += "\n\n===== 资料 =====\n" + offer_brief(db, offer, base_es=False)
    system += f"\n\n===== 写这封{what}用的资料 =====\n" + ctx["context"]
    system += "\n\n===== 求职者现在的草稿 =====\n" + (payload.current.strip() or "（还没有内容）")
    turns = [{"role": t.role, "content": t.content} for t in payload.history[-ASK_TURNS:] if t.content.strip()]
    model = model_name()
    try:
        out = _chat([{"role": "system", "content": system}, *turns, {"role": "user", "content": payload.question}], model, temperature=0.4)
    except ResearchError as e:
        raise HTTPException(502, detail={"code": e.code, "params": e.params}) from e
    text = str(out.get("text") or "").strip()
    if not text:
        raise HTTPException(502, detail={"code": "errors.chat_empty"})
    return {"text": text, "model": model}


# ---------- the queue ----------

def outbox_dict(row) -> dict:
    out = dict(row)
    out["error"] = json.loads(out["error"]) if out["error"] else None
    out["draft"] = json.loads(out["draft"]) if out.get("draft") else None
    out["attachments"] = [{k: f[k] for k in ("id", "name", "type", "size")} for f in files_of(row)]
    out["quote"] = bool(out.get("quote"))
    out["forward_files"] = bool(out.get("forward_files"))
    return out


def outbox_row(db: sqlite3.Connection, outbox_id: int) -> dict:
    return outbox_dict(db.execute("SELECT x.*, o.company FROM outbox x LEFT JOIN offers o ON o.id = x.offer_id WHERE x.id = ?",
                                  (outbox_id,)).fetchone())


# ---------- the files of a mail: kept on disk until it went out (a timed one is sent long after the page sent them) ----------

def files_of(row) -> list[dict]:
    return json.loads(row["attachments"]) if row is not None and row["attachments"] else []


def store_files(db: sqlite3.Connection, outbox_id: int, before: list[dict], keep: list[str], new: list[tuple[str, str, bytes]]) -> None:
    """The files of a mail become the ones of before that are in keep (their ids) plus new; the others are deleted."""
    folder = FILES_DIR / str(outbox_id)
    kept = [f for f in before if f["id"] in keep]
    for f in before:
        if f not in kept:
            (folder / f["id"]).unlink(missing_ok=True)
    if new:
        folder.mkdir(parents=True, exist_ok=True)
    for name, mime, data in new:
        fid = uuid.uuid4().hex
        (folder / fid).write_bytes(data)
        kept.append({"id": fid, "name": name, "type": mime, "size": len(data)})
    db.execute("UPDATE outbox SET attachments = ? WHERE id = ?", (json.dumps(kept, ensure_ascii=False) if kept else "", outbox_id))


def load_files(row) -> list[tuple[str, str, bytes]]:
    folder = FILES_DIR / str(row["id"])
    try:
        return [(f["name"], f["type"], (folder / f["id"]).read_bytes()) for f in files_of(row)]
    except OSError as e:
        raise SendError("reply.files_missing", error=str(e)) from e


def drop_files(outbox_id: int) -> None:
    shutil.rmtree(FILES_DIR / str(outbox_id), ignore_errors=True)


def mail_fields(payload, before: list[dict], strict: bool) -> tuple[str, str, str, list]:
    """(to, cc, bcc, new files) of a mail being queued (strict: the addresses must be right and there must be one) or
    saved as a draft (kept as typed). A message has none of them."""
    if payload.kind != "mail":
        return "", "", "", []
    if strict:
        to, cc, bcc = address_list(payload.to_addr), address_list(payload.cc_addr), address_list(payload.bcc_addr)
        if not (to or cc or bcc):
            raise HTTPException(422, detail={"code": "reply.bad_address"})
    else:
        to, cc, bcc = payload.to_addr.strip(), payload.cc_addr.strip(), payload.bcc_addr.strip()
    new = decode_files(payload.attachments)
    kept = sum(f["size"] for f in before if f["id"] in payload.keep_files)
    if kept + sum(len(f[2]) for f in new) > ATTACH_LIMIT:
        check_size([("", "", b"\0" * (ATTACH_LIMIT + 1))])  # raises errors.mail_attachments_too_big
    return to, cc, bcc, new


def mail_mode(payload) -> str:
    """'' (an answer to ref_id), 'forward' or 'new'."""
    if payload.kind != "mail" or payload.ref_id is None:
        return "new" if payload.kind == "mail" else ""
    return "forward" if payload.mode == "forward" else "new" if payload.mode == "new" else ""


def check_offer(db: sqlite3.Connection, offer_id: int | None) -> None:
    if offer_id is not None:
        get_offer_row(db, offer_id)


def queue(db: sqlite3.Connection, offer_id: int | None, payload: OutboxIn) -> dict:
    """Queues a confirmed mail / message: it goes out at send_at, or now — after the 撤销发送 wait (setting undo_seconds),
    in which POST /outbox/{id}/unsend still takes it back. The send itself happens in the background. The saved draft (or
    failed one opened again) it was written from becomes this one, its files included."""
    offer = get_offer_row(db, offer_id) if offer_id is not None else None
    body = payload.body.strip()
    if payload.kind == "message" and not body:
        raise HTTPException(422, detail={"code": "reply.empty_body"})
    if payload.kind == "mail" and not (body or payload.subject.strip() or payload.attachments or payload.keep_files
                                       or payload.ref_id is not None):
        raise HTTPException(422, detail={"code": "errors.mail_empty"})
    now = datetime.now()
    send_at = payload.send_at.replace(tzinfo=None) if payload.send_at else now
    later = send_at > now + timedelta(seconds=NOW_GRACE)
    undo = 0 if later else get_settings(db)["undo_seconds"]
    draft = None
    if payload.draft_id is not None:
        draft = db.execute("SELECT * FROM outbox WHERE id = ? AND status IN ('draft', 'failed')", (payload.draft_id,)).fetchone()
    before = files_of(draft)
    subject = in_reply_to = ""
    if payload.kind == "mail":
        require_login(db)
        subject = payload.subject.strip()
        if payload.ref_id is not None:
            row = db.execute("SELECT message_id FROM emails WHERE id = ?", (payload.ref_id,)).fetchone()
            in_reply_to = row["message_id"] if row else ""
    else:
        source = check_message_site(offer)
        if later and not all(get_login(db, source).get(k) for k in ("email", "password")):
            # a timed send runs without anybody to log in by hand
            raise HTTPException(400, detail={"code": "reply.needs_login", "params": {"site": JOBS[source].label}})
    to_addr, cc_addr, bcc_addr, new = mail_fields(payload, before, strict=True)
    due = (send_at if later else now + timedelta(seconds=undo)).isoformat(timespec="seconds")
    ai = json.dumps({"draft": payload.ai_draft, "tunes": payload.ai_tunes}, ensure_ascii=False) if payload.ai_draft.strip() else None
    # the 关联待办 is kept with the draft meta: it is confirmed when the reply has gone out (deliver), and stays linked when the
    # reply is taken back to the drafts
    meta = json.loads(draft["draft"]) if draft is not None and draft["draft"] else {}
    if payload.action_id or "action_id" in payload.model_fields_set:
        meta["action_id"] = payload.action_id or None
    meta_json = json.dumps(meta, ensure_ascii=False) if meta else None
    values = (offer_id, payload.kind, payload.ref_id, mail_mode(payload), to_addr, cc_addr, bcc_addr, int(payload.quote),
              int(payload.forward_files), subject, in_reply_to, payload.html if payload.kind == "mail" else "", body, due, ai, meta_json)
    if draft is not None:
        outbox_id = draft["id"]
        db.execute("UPDATE outbox SET offer_id = ?, kind = ?, ref_id = ?, mode = ?, to_addr = ?, cc_addr = ?, bcc_addr = ?, quote = ?,"
                   " forward_files = ?, subject = ?, in_reply_to = ?, html = ?, body = ?, send_at = ?, ai = ?, draft = ?, status = 'pending',"
                   " error = NULL WHERE id = ?", (*values, outbox_id))
    else:
        outbox_id = db.execute(
            "INSERT INTO outbox (offer_id, kind, ref_id, mode, to_addr, cc_addr, bcc_addr, quote, forward_files, subject, in_reply_to,"
            " html, body, send_at, ai, draft, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (*values, now_iso())).lastrowid
    store_files(db, outbox_id, before, payload.keep_files if payload.kind == "mail" else [], new)
    db.commit()
    if not later:
        timer = threading.Timer(undo + 0.5, dispatch_due)
        timer.daemon = True
        timer.start()
    return {**outbox_row(db, outbox_id), "undo_seconds": undo}


def draft_meta(payload: OutboxDraftIn) -> str:
    """What the AI dialog was writing from (its points, the to-do), and what the AI wrote and was asked to change."""
    return json.dumps({"instruction": payload.instruction, "action_id": payload.action_id, "ai_draft": payload.ai_draft,
                       "ai_tunes": payload.ai_tunes}, ensure_ascii=False)


def save_new_draft(db: sqlite3.Connection, offer_id: int | None, payload: OutboxDraftIn) -> dict:
    check_offer(db, offer_id)
    to_addr, cc_addr, bcc_addr, new = mail_fields(payload, [], strict=False)
    outbox_id = db.execute(
        "INSERT INTO outbox (offer_id, kind, ref_id, mode, to_addr, cc_addr, bcc_addr, quote, forward_files, subject, html, body,"
        " send_at, status, draft, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'draft', ?, ?)",
        (offer_id, payload.kind, payload.ref_id, mail_mode(payload), to_addr, cc_addr, bcc_addr, int(payload.quote),
         int(payload.forward_files), payload.subject.strip(), payload.html, payload.body, now_iso(), draft_meta(payload),
         now_iso())).lastrowid
    store_files(db, outbox_id, [], [], new)
    db.commit()
    return outbox_row(db, outbox_id)


@router.get("/offers/{offer_id}/outbox")
def list_outbox(offer_id: int, db: sqlite3.Connection = Depends(get_db)):
    return [outbox_dict(r) for r in db.execute("SELECT * FROM outbox WHERE offer_id = ? ORDER BY id DESC LIMIT 50", (offer_id,))]


@router.post("/offers/{offer_id}/outbox", status_code=201)
def create_outbox(offer_id: int, payload: OutboxIn, db: sqlite3.Connection = Depends(get_db)):
    """Queues a reply of the company page (AI 回复): see queue."""
    return queue(db, offer_id, payload)


@router.post("/offers/{offer_id}/outbox/drafts", status_code=201)
def save_draft(offer_id: int, payload: OutboxDraftIn, db: sqlite3.Connection = Depends(get_db)):
    """保存草稿: keeps a mail / message the user is writing (status 'draft', never sent by itself), files included. Returns it."""
    return save_new_draft(db, offer_id, payload)


# the mail page: its mails need no company (offer_id in the body; None = the matcher decides once it is sent)

@router.get("/outbox")
def list_mail_outbox(view: Literal["drafts", "scheduled"] = "drafts", db: sqlite3.Connection = Depends(get_db)):
    """The 草稿 (drafts, and mails that failed) or 定时 (waiting to go out) tab of the mail page: the mails of every company."""
    statuses = OUTBOX_VIEWS[view]
    rows = db.execute(f"SELECT x.*, o.company FROM outbox x LEFT JOIN offers o ON o.id = x.offer_id WHERE x.kind = 'mail'"
                      f" AND x.status IN ({','.join('?' * len(statuses))}) ORDER BY x.send_at {'DESC' if view == 'drafts' else 'ASC'}, x.id DESC",
                      statuses)
    return [outbox_dict(r) for r in rows]


@router.post("/outbox", status_code=201)
def create_mail_outbox(payload: OutboxIn, db: sqlite3.Connection = Depends(get_db)):
    """Sends a mail written on the mail page (now, after the 撤销发送 wait, or at send_at): see queue."""
    if payload.kind != "mail":
        raise HTTPException(422, detail={"code": "reply.message_unsupported"})
    return queue(db, payload.offer_id, payload)


@router.post("/outbox/drafts", status_code=201)
def save_mail_draft(payload: OutboxDraftIn, db: sqlite3.Connection = Depends(get_db)):
    """A draft of the mail page (saved by itself while it is written, as Gmail does)."""
    return save_new_draft(db, payload.offer_id, payload)


@router.put("/outbox/drafts/{outbox_id}")
def update_draft(outbox_id: int, payload: OutboxDraftIn, db: sqlite3.Connection = Depends(get_db)):
    """Saves a draft again as it stands now (its time is the time of this save). Returns it. A failed reply that was opened
    to be changed becomes a draft this way."""
    row = db.execute("SELECT * FROM outbox WHERE id = ? AND status IN ('draft', 'failed')", (outbox_id,)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "reply.not_found"})
    to_addr, cc_addr, bcc_addr, new = mail_fields(payload, files_of(row), strict=False)
    offer_id = row["offer_id"] if "offer_id" not in payload.model_fields_set else payload.offer_id
    check_offer(db, offer_id)
    db.execute("UPDATE outbox SET offer_id = ?, mode = ?, to_addr = ?, cc_addr = ?, bcc_addr = ?, quote = ?, forward_files = ?,"
               " subject = ?, html = ?, body = ?, draft = ?, send_at = ?, status = 'draft', error = NULL WHERE id = ?",
               (offer_id, mail_mode(payload), to_addr, cc_addr, bcc_addr, int(payload.quote), int(payload.forward_files),
                payload.subject.strip(), payload.html, payload.body, draft_meta(payload), now_iso(), outbox_id))
    store_files(db, outbox_id, files_of(row), payload.keep_files, new)
    db.commit()
    return outbox_row(db, outbox_id)


@router.post("/outbox/{outbox_id}/unsend")
def unsend_outbox(outbox_id: int, db: sqlite3.Connection = Depends(get_db)):
    """撤销发送 / 取消定时: a mail that has not started to go out goes back to the drafts, as it was written. Returns it."""
    if not db.execute("UPDATE outbox SET status = 'draft', send_at = ? WHERE id = ? AND status = 'pending'",
                      (now_iso(), outbox_id)).rowcount:
        if db.execute("SELECT 1 FROM outbox WHERE id = ?", (outbox_id,)).fetchone():
            raise HTTPException(409, detail={"code": "reply.too_late"})
        raise HTTPException(404, detail={"code": "reply.not_found"})
    db.commit()
    return outbox_row(db, outbox_id)


@router.post("/outbox/{outbox_id}/send-now")
def send_now_outbox(outbox_id: int, db: sqlite3.Connection = Depends(get_db)):
    """立即发送: a waiting reply goes out now instead of at its time (no 撤销发送 wait: the user just confirmed it). Returns it."""
    if not db.execute("UPDATE outbox SET send_at = ? WHERE id = ? AND status = 'pending'", (now_iso(), outbox_id)).rowcount:
        if db.execute("SELECT 1 FROM outbox WHERE id = ?", (outbox_id,)).fetchone():
            raise HTTPException(409, detail={"code": "reply.too_late"})
        raise HTTPException(404, detail={"code": "reply.not_found"})
    db.commit()
    threading.Thread(target=dispatch_due, daemon=True).start()
    return outbox_row(db, outbox_id)


@router.delete("/outbox/{outbox_id}", status_code=204)
def delete_outbox(outbox_id: int, db: sqlite3.Connection = Depends(get_db)):
    """Cancels a waiting reply, or clears a finished one. One that is being sent cannot be taken back."""
    if db.execute("DELETE FROM outbox WHERE id = ? AND status != 'sending'", (outbox_id,)).rowcount == 0:
        if db.execute("SELECT 1 FROM outbox WHERE id = ?", (outbox_id,)).fetchone():
            raise HTTPException(409, detail={"code": "reply.sending"})
        raise HTTPException(404, detail={"code": "reply.not_found"})
    db.commit()
    drop_files(outbox_id)
    return Response(status_code=204)


@router.post("/outbox/{outbox_id}/retry")
def retry_outbox(outbox_id: int, db: sqlite3.Connection = Depends(get_db)):
    """重新发送: puts a failed reply back in the queue to go out at once, as it was written. Returns it."""
    row = db.execute("SELECT * FROM outbox WHERE id = ?", (outbox_id,)).fetchone()
    if row is None:
        raise HTTPException(404, detail={"code": "reply.not_found"})
    if row["status"] != "failed":
        raise HTTPException(409, detail={"code": "reply.not_failed"})
    if row["kind"] == "mail":
        require_login(db)
    db.execute("UPDATE outbox SET status = 'pending', error = NULL, send_at = ? WHERE id = ? AND status = 'failed'",
               (now_iso(), outbox_id))
    db.commit()
    threading.Thread(target=dispatch_due, daemon=True).start()
    return outbox_row(db, outbox_id)


# ---------- sending ----------

def deliver_mail(db: sqlite3.Connection, row) -> int | None:
    """Sends a queued mail as Gmail does (mail.send_and_store: Reply-To, the thread, the quote, the files, the rich text);
    a forward carries the files of the mail forwarded, read from Gmail now. The sent mail joins its company (the inbox
    fetch never sees it). Returns that company."""
    login = get_login(db, "gmail")
    if not (login.get("email") and login.get("password")):
        raise SendError("errors.mail_not_configured")
    ref = None
    if row["ref_id"] is not None:
        try:
            ref = fetch_mail(db, row["ref_id"])
        except HTTPException:  # the mail answered was deleted meanwhile: it goes out as a mail of its own
            ref = None
    kind = "new" if ref is None or row["mode"] == "new" else "forward" if row["mode"] == "forward" else "reply"
    files = load_files(row)
    if kind == "forward" and row["forward_files"] and (ref["attachments"] or ref["refs"] is None):
        try:  # a mail stored before attachment names were kept (refs NULL) may have files all the same
            files = original_files(db, login, ref) + files
        except HTTPException as e:
            if ref["attachments"]:
                raise SendError(e.detail["code"], **e.detail.get("params", {})) from e
    try:
        _, offer_id = send_and_store(db, login, to=row["to_addr"], cc=row["cc_addr"], bcc=row["bcc_addr"], subject=row["subject"],
                                     body=row["body"], ref=ref, kind=kind, quote=True, files=files,  # always, as Gmail
                                     offer_id=row["offer_id"], html=row["html"])
    except MailError as e:
        raise SendError(e.code, **e.params) from e
    drop_files(row["id"])
    gmail_kick()  # the company label of the sent mail
    return offer_id


def run_sender(db: sqlite3.Connection, source: str, external_id: str, text: str) -> None:
    """Runs the Chrome sender and waits for what it reports; raises SendError unless it says the reply went out."""
    run_chrome(db, source, SENDER_MODULE, f"{source}_reply.log",
               {"OFFER_REPLY": json.dumps({"source": source, "external_id": external_id, "text": text}, ensure_ascii=False)})


def run_chrome(db: sqlite3.Connection, source: str, module: str, log_name: str, job_env: dict) -> None:
    """Runs a Chrome job module (sync/*.py that writes to the site) and waits for what it reports; raises SendError unless
    it reports a result."""
    log_path = DATA_DIR / log_name
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1",
           "OFFER_LOGIN": json.dumps(get_login(db, source), ensure_ascii=False), **job_env}
    outcome = None
    with open(log_path, "w", encoding="utf-8") as log:
        proc = subprocess.Popen(
            [sys.executable, "-m", module],
            cwd=BACKEND_DIR, env=env, stdout=subprocess.PIPE, stderr=log, text=True, encoding="utf-8")
        timer = threading.Timer(SEND_TIMEOUT, stop_tree, (proc,))
        timer.start()
        try:
            for line in proc.stdout:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if event.get("state") in ("result", "error"):
                    outcome = event
                    break
            try:
                proc.wait(timeout=EXIT_GRACE)
            except subprocess.TimeoutExpired:
                stop_tree(proc)  # the sender has said what happened: its browser must be gone even if closing it hangs
        finally:
            timer.cancel()
            stop_tree(proc)
    if outcome and outcome["state"] == "result":
        return
    if outcome:
        raise SendError(outcome.get("code") or "reply.failed", **(outcome.get("params") or {}))
    raise SendError("sync.process_exited", log=log_path.name)


def deliver_message(db: sqlite3.Connection, row) -> None:
    offer = get_offer_row(db, row["offer_id"])
    source = check_message_site(offer)
    if JOBS[source].snapshot()["state"] in RUNNING or not claim_profile(source):
        raise Busy
    try:
        run_sender(db, source, str(offer["external_id"]), row["body"])
    finally:
        release_profile(source)
    try:  # the sent message joins the company's thread at once; the next sync finds it on the site and takes this row over
        db.execute(
            "INSERT OR IGNORE INTO messages (offer_id, source, external_id, direction, sender, body, sent_at, fetched_at, unread)"
            " VALUES (?, ?, ?, 'out', '', ?, ?, ?, 0)",  # no name: the page shows 'me' in the user's language
            (row["offer_id"], source, f"{SENT_PREFIX}{row['id']}", row["body"], now_iso(), now_iso()))
    except sqlite3.Error:
        traceback.print_exc()


def analyze_after_send(offer_id: int) -> None:
    """A reply that went out is read by the AI 分析 of the company at once: the to-do it answers is done now, and what it
    says (a date the user offered, …) may make new ones. Waits for an analysis under way; one that read it already leaves
    nothing new to read (no AI call)."""
    from .auto_ai import LANG, stored  # auto_ai imports analyze, as this module does

    deadline = time.monotonic() + ANALYZE_WAIT
    db = connect()
    try:
        lang = stored(db, LANG) or "zh"
        offer = get_offer_row(db, offer_id)
        while True:
            try:
                with claimed(offer_id):
                    if (content := analyze_offer(db, offer, lang)) is not None:
                        save_analysis(db, offer_id, content)
                return
            except HTTPException as e:
                if e.detail.get("code") != "analyze.running" or time.monotonic() > deadline:
                    raise
                time.sleep(2)
    except Exception:  # noqa: BLE001  no AI set up, …: the reply is sent all the same; the 分析 button tries again
        traceback.print_exc()
    finally:
        db.close()


def confirm_linked(db: sqlite3.Connection, row) -> None:
    """The 关联待办 of a reply that went out is 已确认 now (a reply taken back, cancelled or failed leaves it open)."""
    action_id = (json.loads(row["draft"]) if row["draft"] else {}).get("action_id")
    if not action_id or row["offer_id"] is None:
        return
    try:
        set_confirmed(db, row["offer_id"], action_id, now_iso())
    except HTTPException:  # the analysis was made again without that to-do: nothing to confirm
        pass
    except Exception:  # noqa: BLE001  the reply went out all the same
        traceback.print_exc()


def deliver(outbox_id: int) -> None:
    db = connect()
    try:
        if not db.execute("UPDATE outbox SET status = 'sending' WHERE id = ? AND status = 'pending'", (outbox_id,)).rowcount:
            return  # taken by another thread, or cancelled
        db.commit()
        row = db.execute("SELECT * FROM outbox WHERE id = ?", (outbox_id,)).fetchone()
        if row is None:
            return
        error = None
        offer_id = row["offer_id"]
        try:
            if row["kind"] in SITE_ACTIONS:
                from .site_action import deliver_site_action  # imports this module
                deliver_site_action(db, row)
            elif row["kind"] == "mail":
                offer_id = deliver_mail(db, row)
            else:
                deliver_message(db, row)
        except Busy:
            db.execute("UPDATE outbox SET status = 'pending' WHERE id = ?", (outbox_id,))
            db.commit()
            return
        except SendError as e:
            error = {"code": e.code, "params": e.params}
        except Exception as e:  # noqa: BLE001  whatever it was, the reply is not tried again by itself
            traceback.print_exc()
            error = {"code": "reply.failed", "params": {"error": str(e)}}
        if error:
            db.execute("UPDATE outbox SET status = 'failed', error = ? WHERE id = ?", (json.dumps(error, ensure_ascii=False), outbox_id))
        else:
            db.execute("UPDATE outbox SET status = 'sent', error = NULL, sent_at = ? WHERE id = ?", (now_iso(), outbox_id))
            if row["kind"] in SITE_ACTIONS:
                pass  # deliver_site_action wrote the offer's new status and its timeline entry
            elif row["kind"] == "mail":
                # a mail of the mail page found its company only now (the matcher): the company page lists it from now on
                db.execute("UPDATE outbox SET offer_id = ? WHERE id = ?", (offer_id, outbox_id))
                if offer_id is not None:
                    code = "events.reply_sent_mail" if row["ref_id"] is not None and row["mode"] == "" else "events.sent_mail"
                    add_coded_event(db, offer_id, "message", code, now_iso(), {"to": row["to_addr"] or row["cc_addr"] or row["bcc_addr"]},
                                    note=row["body"][:300])
            else:
                code = "events.reply_sent_message" if row["ref_id"] is not None else "events.sent_message"
                add_coded_event(db, row["offer_id"], "message", code, now_iso(), {}, note=row["body"][:300])
            if row["kind"] in ("mail", "message") and row["ai"]:
                record_sample(db, offer_id, row["kind"], json.loads(row["ai"]), row["body"])
            if row["kind"] in ("mail", "message"):
                confirm_linked(db, row)  # commits with the rest: the page sees 'sent' and the to-do confirmed together
        db.commit()
        if not error and row["ai"]:
            learn_soon()
        if not error and row["kind"] not in SITE_ACTIONS and offer_id is not None:
            threading.Thread(target=analyze_after_send, args=(offer_id,), daemon=True).start()
    finally:
        db.close()


def dispatch_due() -> None:
    """Starts the send of every waiting reply whose time has come (each in its own thread, a slow Chrome holds up no mail)."""
    db = connect()
    try:
        due = [r["id"] for r in db.execute("SELECT id FROM outbox WHERE status = 'pending' AND send_at <= ? ORDER BY send_at, id", (now_iso(),))]
    finally:
        db.close()
    for outbox_id in due:
        threading.Thread(target=deliver, args=(outbox_id,), daemon=True).start()


def _loop() -> None:
    while True:
        try:
            dispatch_due()  # the first look also sends what fell due while the app was closed
        except Exception:  # noqa: BLE001  a broken tick must not end the queue
            traceback.print_exc()
        if _stop.wait(TICK):
            return


def start_outbox() -> None:
    global _thread
    if _thread and _thread.is_alive():
        return
    db = connect()
    try:  # a send cut off by the app closing may or may not have gone out: it is not sent again
        db.execute("UPDATE outbox SET status = 'failed', error = ? WHERE status = 'sending'",
                   (json.dumps({"code": "reply.interrupted", "params": {}}),))
        db.commit()
    finally:
        db.close()
    _stop.clear()
    _thread = threading.Thread(target=_loop, name="outbox", daemon=True)
    _thread.start()


def stop_outbox() -> None:
    _stop.set()
