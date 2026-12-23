from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Status = Literal["reviewing", "interviewing", "onhold", "offered", "accepted", "declined", "rejected", "closed"]
EventType = Literal["message", "casual", "interview", "test", "offer", "note", "next", "status"]
Interest = Literal["", "want", "follow", "practice"]  # 公司性质: 想去 / 关注 / 练手, "" = unset

STATUS_LABELS = {
    "reviewing": "考虑中",
    "casual": "说明会/面谈",
    "es": "ES提出",
    "interviewing": "选考中",
    "onhold": "暂挂",
    "offered": "内定",
    "accepted": "已接受",
    "declined": "已拒绝",
    "rejected": "被拒绝",
    "closed": "已结束",
}
ACTIVE_STATUSES = ("reviewing", "interviewing", "onhold", "offered")
# status only moves forward along FLOW (skipping is fine); accepted / declined / rejected / closed end it from any open state
STATUS_FLOW = ("reviewing", "interviewing", "onhold", "offered")
FINAL_STATUSES = ("accepted", "declined", "rejected", "closed")
# 暂挂 is the one exception to "forward only": it swaps with 选考中 in either direction
SWAP_STATUSES = ("interviewing", "onhold")
# site -> the external_status of an offer there that still waits for my answer (承認 / 受諾 or 辞退); once it shows
# another one the offer was answered, and its reply deadline is met
WAITING_LABELS = {
    "offerbox": ("承認待ち", "再オファー", "保留"),
    "techoffer": ("未回答", "保留"),
}


# site -> the external_status of an offer I approved there that can still be given up (OfferBox: オファー承認の取り消し)
APPROVED_LABELS = {"offerbox": ("承認済",)}


def can_move(current: str, new: str) -> bool:
    if new == current:
        return True
    if current in FINAL_STATUSES:
        return False
    if new in FINAL_STATUSES:
        return True
    if current in SWAP_STATUSES and new in SWAP_STATUSES:
        return True
    return STATUS_FLOW.index(new) > STATUS_FLOW.index(current)


class OfferIn(BaseModel):
    company: str = Field(min_length=1, max_length=200)
    position: str = ""
    source: str = "其他"
    source_url: str = ""
    status: Status = "reviewing"
    salary_min: int | None = Field(None, ge=0)
    salary_max: int | None = Field(None, ge=0)
    location: str = ""
    work_style: str = ""
    contact: str = ""
    received_at: date | None = None
    deadline: date | None = None
    next_action: str = ""
    next_action_at: date | None = None
    next_action_note: str = ""
    next_action_type: str = Field("", max_length=50)
    rating: int = Field(0, ge=0, le=5)
    interest: Interest = ""
    tags: str = ""
    notes: str = ""
    mypage_url: str = Field("", max_length=2000)
    mypage_account: str = Field("", max_length=200)
    mypage_password: str = Field("", max_length=200)

    @model_validator(mode="after")
    def check_salary(self):
        if self.salary_min is not None and self.salary_max is not None and self.salary_min > self.salary_max:
            raise ValueError("errors.salary_range")
        return self


class OfferPatch(BaseModel):
    """Partial update; only fields that are sent get written."""
    company: str | None = Field(None, min_length=1, max_length=200)
    position: str | None = None
    source: str | None = None
    source_url: str | None = None
    status: Status | None = None
    salary_min: int | None = Field(None, ge=0)
    salary_max: int | None = Field(None, ge=0)
    location: str | None = None
    work_style: str | None = None
    contact: str | None = None
    received_at: date | None = None
    deadline: date | None = None
    next_action: str | None = None
    next_action_at: date | None = None
    next_action_note: str | None = None
    next_action_type: str | None = Field(None, max_length=50)
    rating: int | None = Field(None, ge=0, le=5)
    interest: Interest | None = None
    tags: str | None = None
    notes: str | None = None
    mypage_url: str | None = Field(None, max_length=2000)
    mypage_account: str | None = Field(None, max_length=200)
    mypage_password: str | None = Field(None, max_length=200)


Degree = Literal["bachelor", "master", "doctor"]
class LoginPatch(BaseModel):
    """Site login used by sync to fill the login form; None leaves a field as is, '' clears it."""
    email: str | None = Field(None, max_length=200)
    password: str | None = Field(None, max_length=200)  # echoed back as typed (the settings page shows it)


class SettingsPatch(BaseModel):
    locale: Literal["zh", "en", "ja"] | None = None  # the AI output language (the settings page asks before changing it)
    degree: Degree | None = None
    ai_provider: Literal["deepseek", "chatgpt", "qwen"] | None = None
    deepseek_model: str | None = Field(None, max_length=100, pattern=r"^[A-Za-z0-9._-]+$")  # any id from GET /api/ai/models
    chatgpt_model: str | None = Field(None, max_length=100, pattern=r"^[A-Za-z0-9._-]+$")
    qwen_model: str | None = Field(None, max_length=200, pattern=r"^[A-Za-z0-9._:/@-]+$")  # Ollama qwen3:8b, vLLM Qwen/Qwen3-8B
    deepseek_api_key: str | None = Field(None, max_length=300)  # '' clears it; echoed back as typed (the settings page shows it)
    benchmark_company: str | None = Field(None, max_length=200)  # '' clears it
    whisper_model: Literal["tiny", "base", "small", "medium", "large-v3-turbo"] | None = None  # media.WHISPER_MODELS
    auto_analyze: bool | None = None
    auto_research: bool | None = None
    update_check: Literal[0, 1440, 4320, 10080] | None = None  # minutes between update checks (1, 3, 7 days), 0 = off (system.py)
    auto_update: bool | None = None  # install a new version as soon as it is found (system.py)
    allow_remote: bool | None = None  # other devices of the network may open the app (frontend/accessGuard.js)
    mail_from_name: str | None = Field(None, max_length=100)  # '' = the 氏名 of the エントリーシート
    mail_signature: str | None = Field(None, max_length=5000)
    undo_seconds: Literal[0, 5, 10, 20, 30] | None = None  # database.UNDO_CHOICES
    gmail_sync: bool | None = None
    gmail_labels: bool | None = None
    mail_style: str | None = Field(None, max_length=8000)
    mail_style_auto: bool | None = None
    withdraw_topics: list[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]] | None = Field(None, max_length=30)
    # gmail: email = the address, password = a Google app password (not the account password)
    logins: dict[Literal["offerbox", "techoffer", "gmail"], LoginPatch] | None = None


class SetupIn(BaseModel):
    """First-run screen: the AI output language (also the starting interface language) and the applicant's degree."""
    locale: Literal["zh", "en", "ja"]
    degree: Degree


# a site sync, the mail fetch ("gmail"), or a calendar sync ("calendar_google" / "calendar_icloud", see calsync)
TaskSource = Literal["offerbox", "techoffer", "gmail", "calendar_google", "calendar_icloud"]


class SyncTaskIn(BaseModel):
    """A scheduled site sync / mail fetch: every interval_minutes, or every day at daily_time (local HH:MM)."""
    source: TaskSource
    mode: Literal["interval", "daily"]
    interval_minutes: int | None = Field(None, ge=30, le=7 * 24 * 60)
    daily_time: str | None = Field(None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    enabled: bool = True

    @model_validator(mode="after")
    def check_mode(self):
        if self.mode == "interval" and self.interval_minutes is None:
            raise ValueError("interval_minutes is required for mode 'interval'")
        if self.mode == "daily" and self.daily_time is None:
            raise ValueError("daily_time is required for mode 'daily'")
        return self


class SyncTaskPatch(BaseModel):
    source: TaskSource | None = None
    mode: Literal["interval", "daily"] | None = None
    interval_minutes: int | None = Field(None, ge=30, le=7 * 24 * 60)
    daily_time: str | None = Field(None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    enabled: bool | None = None


EsStatus = Literal["draft", "submitted", "passed", "failed"]


EsKind = Literal["section", "text", "textarea", "choice", "multi"]


class EsQuestionIn(BaseModel):
    id: int | None = None  # existing question: keeps its saved answers; omitted = new question
    kind: EsKind = "textarea"  # section = heading only; choice = pick one; multi = pick several
    group: str = Field("", max_length=300)  # fields with the same group sit under one heading
    question: str = Field("", max_length=500)
    options: list[str] = Field(default_factory=list, max_length=30)


class EntrySheetIn(BaseModel):
    """Title plus the question list shared by every version of the sheet (built-in questions come with it)."""
    title: str = Field(min_length=1, max_length=200)
    questions: list[EsQuestionIn] = Field(default_factory=list, max_length=80)


class EsVersionIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    offer_id: int | None = None
    status: EsStatus = "draft"
    deadline: date | None = None
    copy_from: int | None = None  # version whose current answers seed the new one
    blank: bool = False  # started from scratch: none of the shared その他の内容 cards, only cards added to it


class EsVersionPatch(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    offer_id: int | None = None  # sent as null = unlink
    status: EsStatus | None = None
    deadline: date | None = None


class EsCardIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    kind: Literal["education", "pr", "research", "motivation", "skills", "custom"] = "education"  # only used when creating
    version_id: int | None = None  # only used when creating: set = a card of that (company) version only


class EsFieldIn(BaseModel):
    question: str = Field("", max_length=500)  # what this box of a card asks; '' = the card's plain 本文


class EsCardOrder(BaseModel):
    ids: list[int] = Field(max_length=100)  # card ids in the wanted order


class EsAnswerIn(BaseModel):
    text: str = Field("", max_length=20000)


class ChatFileIn(BaseModel):
    """An image or document sent with a question to 询问 AI, as base64."""
    name: str = Field("", max_length=255)
    type: str = Field(max_length=200)
    data: str


class ChatIn(BaseModel):
    """A question to 询问 AI (offer_chat.py): a text, files, or both."""
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field("", max_length=4000)
    thread_id: int | None = None  # null = start a new conversation with this question
    attachments: list[ChatFileIn] = Field(default_factory=list, max_length=10)
    # the AI picked next to the question box (GET /api/ai/choices); null = the one of the settings page
    provider: Literal["deepseek", "chatgpt", "qwen"] | None = None
    model: str | None = Field(None, max_length=200, pattern=r"^[A-Za-z0-9._:/@-]+$")

    @model_validator(mode="after")
    def _not_empty(self):
        if not self.text and not self.attachments:
            raise ValueError("errors.chat_empty_question")
        return self


class EsGenerateIn(BaseModel):
    current: str = Field("", max_length=20000)  # the box's text as shown, which may not be saved yet
    instruction: str = Field("", max_length=1000)  # the user's extra wish, e.g. 更简短 / 强调团队经历


class ImageGroupIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)


class ImagePatch(BaseModel):
    group_id: int | None = None  # null = 未分组


class QuestionIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    category: str = Field("", max_length=50)
    question: str = Field(min_length=1, max_length=1000)
    note: str = Field("", max_length=5000)
    offer_id: int | None = None  # None = for any company
    starred: bool = False
    asked: bool = False


class QuestionPatch(BaseModel):
    """Partial update; only fields that are sent get written (offer_id sent as null = for any company)."""
    model_config = ConfigDict(str_strip_whitespace=True)
    category: str | None = Field(None, max_length=50)
    question: str | None = Field(None, min_length=1, max_length=1000)
    note: str | None = Field(None, max_length=5000)
    offer_id: int | None = None
    starred: bool | None = None
    asked: bool | None = None


class MailPatch(BaseModel):
    """Only the fields that are sent change: offer_id (null = take it out of its company), ignored, read and archived."""
    offer_id: int | None = None
    ignored: bool | None = None
    read: bool | None = None
    archived: bool | None = None  # 归档 (out of the Gmail inbox) / back to the inbox


class MessagePatch(BaseModel):
    read: bool  # False = back to unread


class MailAttachmentIn(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    type: str = Field("", max_length=255)  # MIME type; '' = application/octet-stream
    data: str  # base64 of the file


class MailExcludeIn(BaseModel):
    """A sender to leave out: 'name@host' (one address) or '@host' (a whole domain); a bare 'host' means the domain."""
    model_config = ConfigDict(str_strip_whitespace=True)
    pattern: str = Field(min_length=1, max_length=320)


class EventIn(BaseModel):
    type: EventType = "note"
    title: str = Field(min_length=1, max_length=300)
    happened_at: datetime
    note: str = ""


ScheduleType = Literal["briefing", "casual", "interview", "test", "aptitude", "internship", "deadline", "other"]


class ScheduleIn(BaseModel):
    type: ScheduleType = "interview"
    title: str = Field(min_length=1, max_length=300)
    start_at: datetime
    end_at: datetime | None = None
    all_day: bool = False
    due: bool = False  # 截止日程: start_at is the day of the deadline (always all_day), no end
    location: str = Field("", max_length=300)
    url: str = Field("", max_length=1000)
    note: str = Field("", max_length=5000)
    remind_minutes: int | None = Field(60, ge=0, le=60 * 24 * 14)  # null = no reminder
    done: bool = False

    @model_validator(mode="after")
    def check_range(self):
        if self.end_at is not None and self.end_at.replace(tzinfo=None) < self.start_at.replace(tzinfo=None):
            raise ValueError("errors.schedule_end_before_start")
        return self


class ScheduleParseIn(BaseModel):
    """A message or mail to read the appointments out of; sent_at (its send time) anchors dates written without a year."""
    text: str = Field(min_length=1, max_length=50000)
    subject: str = Field("", max_length=1000)
    sent_at: datetime | None = None


class ReplyDraftIn(BaseModel):
    """Asks for an AI draft answering one mail / message of an offer (ref_id), or a new one to the company (no ref_id);
    instruction = what the user wants it to say."""
    kind: Literal["mail", "message"]
    ref_id: int | None = None
    instruction: str = Field("", max_length=2000)
    current: str = Field("", max_length=20000)  # the draft as it stands on the page: given = revise it as instruction says
    selection: str = Field("", max_length=10000)  # a part of current: only it is rewritten
    action_id: str | None = Field(None, max_length=40)  # a to-do of the company's AI 分析 the mail / message is about (关联待办)


class ReplyAskTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=20000)


class ReplyAskIn(BaseModel):
    """A question asked beside a draft (询问 AI of the reply dialog): about the mail / message answered (ref_id), the
    company or the draft as it stands (current); history = the earlier questions and answers of the dialog."""
    model_config = ConfigDict(str_strip_whitespace=True)
    kind: Literal["mail", "message"]
    ref_id: int | None = None
    current: str = Field("", max_length=20000)
    question: str = Field(min_length=1, max_length=2000)
    history: list[ReplyAskTurn] = Field(default_factory=list, max_length=40)
    action_id: str | None = Field(None, max_length=40)


class OutboxIn(BaseModel):
    """A reply the user confirmed. send_at None (or a time already past) = send now."""
    kind: Literal["mail", "message"]
    ref_id: int | None = None
    to_addr: str = Field("", max_length=5000)  # mail only, as are the next six: address lists ('Name <a@b>, c@d')
    cc_addr: str = Field("", max_length=5000)
    bcc_addr: str = Field("", max_length=5000)
    subject: str = Field("", max_length=998)
    quote: bool = True  # the mail answered goes under the text, as Gmail does
    attachments: list[MailAttachmentIn] = Field(default_factory=list, max_length=50)  # files added now
    keep_files: list[str] = Field(default_factory=list, max_length=50)  # ids of the files draft_id has that stay
    body: str = Field("", max_length=100000)  # a message needs one; a mail needs a subject, text, a file or a mail it forwards
    html: str = Field("", max_length=500000)  # the text as rich text (the mail page's editor)
    mode: Literal["reply", "forward", "new"] | None = None  # mail: what is done with ref_id (None = reply when there is one)
    forward_files: bool = True  # a forward carries the files of the mail forwarded (read from Gmail when it goes out)
    offer_id: int | None = None  # POST /outbox (the mail page) only: the company it is about, None = the matcher decides
    ai_draft: str = Field("", max_length=100000)  # what the AI wrote, when it did (the user's changes to it are learned)
    ai_tunes: list[str] = Field(default_factory=list, max_length=30)  # the 微调 requests made of the AI
    send_at: datetime | None = None  # None = now (after the 撤销发送 wait)
    draft_id: int | None = None  # the saved draft (or failed reply) this one was written from: it becomes this one
    action_id: str | None = Field(None, max_length=40)  # 关联待办: confirmed once the reply has gone out (not when it is queued)


class OutboxDraftIn(BaseModel):
    """A mail / message saved as a draft (保存草稿): nothing is checked or sent; it is opened again to go on writing."""
    kind: Literal["mail", "message"]
    ref_id: int | None = None
    to_addr: str = Field("", max_length=5000)
    cc_addr: str = Field("", max_length=5000)
    bcc_addr: str = Field("", max_length=5000)
    subject: str = Field("", max_length=998)
    quote: bool = True
    attachments: list[MailAttachmentIn] = Field(default_factory=list, max_length=50)
    keep_files: list[str] = Field(default_factory=list, max_length=50)  # ids of the files the saved draft has that stay
    body: str = Field("", max_length=100000)
    html: str = Field("", max_length=500000)
    mode: Literal["reply", "forward", "new"] | None = None
    forward_files: bool = True
    offer_id: int | None = None  # POST /outbox/drafts (the mail page) only
    ai_draft: str = Field("", max_length=100000)
    ai_tunes: list[str] = Field(default_factory=list, max_length=30)
    instruction: str = Field("", max_length=2000)
    action_id: str | None = Field(None, max_length=40)


class SchedulePatch(BaseModel):
    """Partial update (e.g. only done); only fields that are sent get written."""
    type: ScheduleType | None = None
    title: str | None = Field(None, min_length=1, max_length=300)
    start_at: datetime | None = None
    end_at: datetime | None = None
    all_day: bool | None = None
    due: bool | None = None
    location: str | None = Field(None, max_length=300)
    url: str | None = Field(None, max_length=1000)
    note: str | None = Field(None, max_length=5000)
    remind_minutes: int | None = Field(None, ge=0, le=60 * 24 * 14)
    done: bool | None = None


class UnavailableDaysIn(BaseModel):
    """Mark days as 不能参加 (the note is set on each, a day already marked keeps its own note when none is given)."""
    dates: list[date] = Field(min_length=1, max_length=366)
    note: str | None = Field(None, max_length=200)
