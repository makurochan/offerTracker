import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = Path(os.environ.get("OFFER_DB", DATA_DIR / "offers.db"))
IMAGES_DIR = DB_PATH.parent / "images"  # uploaded offer images; the DB only keeps their file names

OUTBOX_TABLE = """
CREATE TABLE IF NOT EXISTS outbox (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id      INTEGER REFERENCES offers(id) ON DELETE CASCADE,  -- NULL: a mail of the mail page about no company (yet)
    kind          TEXT    NOT NULL,                  -- 'mail' | 'message' | 'approve' | 'decline' | 'cancel' (site_action.py)
    ref_id        INTEGER,                           -- the mail / message that is answered (or forwarded)
    mode          TEXT    NOT NULL DEFAULT '',       -- mail only, as are the next ten: 'forward' | 'new' | '' = an answer to ref_id
    to_addr       TEXT    NOT NULL DEFAULT '',       -- 'Name <a@b>, c@d'
    cc_addr       TEXT    NOT NULL DEFAULT '',
    bcc_addr      TEXT    NOT NULL DEFAULT '',
    quote         INTEGER NOT NULL DEFAULT 0,        -- 1 = the mail answered / forwarded goes under the text, as Gmail does (mail_reply.py)
    forward_files INTEGER NOT NULL DEFAULT 1,        -- a forward carries the files of the mail forwarded
    attachments   TEXT    NOT NULL DEFAULT '',       -- JSON [{id, name, type, size}]; the files are in outbox_files/<id>/ beside the database
    subject       TEXT    NOT NULL DEFAULT '',
    in_reply_to   TEXT    NOT NULL DEFAULT '',       -- Message-ID of the mail that is answered
    html          TEXT    NOT NULL DEFAULT '',       -- the text as rich text (the mail page's editor); '' = plain body only
    body          TEXT    NOT NULL,
    send_at       TEXT    NOT NULL,                  -- local time, YYYY-MM-DDTHH:MM:SS: due from then on (also after a restart)
    status        TEXT    NOT NULL DEFAULT 'pending', -- draft | pending | sending | sent | failed
    error         TEXT,                              -- JSON {code, params} of a failure
    sent_at       TEXT,
    draft         TEXT,                              -- a saved draft: JSON {instruction, action_id} the AI dialog wrote it from
    ai            TEXT,                              -- JSON {draft, tunes}: what the AI wrote and the changes asked of it (mail_style.py)
    created_at    TEXT    NOT NULL
);
"""

SCHEMA = """
CREATE TABLE IF NOT EXISTS offers (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    company        TEXT    NOT NULL,
    position       TEXT    NOT NULL DEFAULT '',
    source         TEXT    NOT NULL DEFAULT '其他',
    source_url     TEXT    NOT NULL DEFAULT '',
    status         TEXT    NOT NULL DEFAULT 'reviewing',
    salary_min     INTEGER,
    salary_max     INTEGER,
    location       TEXT    NOT NULL DEFAULT '',
    work_style     TEXT    NOT NULL DEFAULT '',
    contact        TEXT    NOT NULL DEFAULT '',
    received_at    TEXT,
    deadline       TEXT,
    next_action    TEXT    NOT NULL DEFAULT '',
    next_action_at TEXT,
    rating         INTEGER NOT NULL DEFAULT 0,
    tags           TEXT    NOT NULL DEFAULT '',
    notes          TEXT    NOT NULL DEFAULT '',
    created_at     TEXT    NOT NULL,
    updated_at     TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id    INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    type        TEXT    NOT NULL DEFAULT 'note',
    title       TEXT    NOT NULL,
    happened_at TEXT    NOT NULL,
    note        TEXT    NOT NULL DEFAULT '',
    created_at  TEXT    NOT NULL
);

-- latest DeepSeek background check per company (report is JSON)
CREATE TABLE IF NOT EXISTS company_reports (
    company    TEXT    PRIMARY KEY,
    offer_id   INTEGER,
    score      INTEGER,
    report     TEXT    NOT NULL,
    model      TEXT    NOT NULL,
    created_at TEXT    NOT NULL
);

-- every company-research run, kept for review: log = JSON {stages, calls} with each DeepSeek exchange
-- (prompt, reasoning, answer); timing = JSON {stages: {code: seconds}, summary_chars} feeds later runs' ETA
CREATE TABLE IF NOT EXISTS research_runs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    company     TEXT    NOT NULL,
    offer_id    INTEGER,
    model       TEXT    NOT NULL DEFAULT '',
    ok          INTEGER NOT NULL DEFAULT 0,
    error       TEXT,                          -- JSON {code, params} when the run failed
    seconds     REAL,
    timing      TEXT    NOT NULL DEFAULT '{}',
    log         TEXT    NOT NULL DEFAULT '{}',
    started_at  TEXT    NOT NULL,
    finished_at TEXT
);

-- job postings (募集要項) fetched from a site; data is the site's raw JSON
CREATE TABLE IF NOT EXISTS job_postings (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id       INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    source         TEXT    NOT NULL,
    external_id    TEXT    NOT NULL,
    title          TEXT    NOT NULL DEFAULT '',
    url            TEXT    NOT NULL DEFAULT '',
    salary_monthly INTEGER,
    summary        TEXT    NOT NULL DEFAULT '',
    data           TEXT    NOT NULL DEFAULT '{}',
    published_at   TEXT,
    fetched_at     TEXT    NOT NULL,
    UNIQUE (source, external_id)
);

-- message threads with companies; direction is 'in' (from company) or 'out' (from me)
CREATE TABLE IF NOT EXISTS messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id    INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    source      TEXT    NOT NULL,
    external_id TEXT    NOT NULL,
    direction   TEXT    NOT NULL DEFAULT 'in',
    sender      TEXT    NOT NULL DEFAULT '',
    category    TEXT    NOT NULL DEFAULT '',
    body        TEXT    NOT NULL DEFAULT '',
    sent_at     TEXT,
    fetched_at  TEXT    NOT NULL,
    unread      INTEGER NOT NULL DEFAULT 0,    -- 1 = a message from the company stored by a sync and not opened yet
    UNIQUE (source, external_id)
);

-- user preferences (key -> JSON value)
CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- エントリーシート: one sheet = basic info + the question list shared by all its versions
CREATE TABLE IF NOT EXISTS entry_sheets (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    name        TEXT    NOT NULL DEFAULT '',
    university  TEXT    NOT NULL DEFAULT '',
    faculty     TEXT    NOT NULL DEFAULT '',
    graduation  TEXT    NOT NULL DEFAULT '',
    contact     TEXT    NOT NULL DEFAULT '',
    created_at  TEXT    NOT NULL,
    updated_at  TEXT    NOT NULL
);

-- a 学歴 entry (小学校, 大学（学部）, ...): its fields are the es_questions rows pointing at it
CREATE TABLE IF NOT EXISTS es_cards (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    sheet_id INTEGER NOT NULL REFERENCES entry_sheets(id) ON DELETE CASCADE,
    name     TEXT    NOT NULL,
    position INTEGER NOT NULL DEFAULT 0,
    kind     TEXT    NOT NULL DEFAULT 'education', -- education / pr: which section the card belongs to
    version_id INTEGER REFERENCES es_versions(id) ON DELETE CASCADE  -- set = only that (company) version has the card
);

CREATE TABLE IF NOT EXISTS es_questions (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    sheet_id  INTEGER NOT NULL REFERENCES entry_sheets(id) ON DELETE CASCADE,
    position  INTEGER NOT NULL DEFAULT 0,
    question  TEXT    NOT NULL DEFAULT '',
    kind      TEXT    NOT NULL DEFAULT 'textarea',  -- section / text / textarea / choice / multi
    grp       TEXT    NOT NULL DEFAULT '',          -- fields sharing a group are shown under one heading
    options   TEXT    NOT NULL DEFAULT '[]',        -- JSON list, for choice / multi
    std       TEXT    NOT NULL DEFAULT '',          -- key of a built-in question (see es_standard.py); '' = custom
    card_id   INTEGER REFERENCES es_cards(id) ON DELETE CASCADE  -- set = a field of a 学歴 card
);

-- a version is one variant of the answers (e.g. 索尼版 / 三菱版), optionally tied to an offer
CREATE TABLE IF NOT EXISTS es_versions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    sheet_id   INTEGER NOT NULL REFERENCES entry_sheets(id) ON DELETE CASCADE,
    name       TEXT    NOT NULL,
    offer_id   INTEGER REFERENCES offers(id) ON DELETE SET NULL,
    status     TEXT    NOT NULL DEFAULT 'draft',
    deadline   TEXT,
    blank      INTEGER NOT NULL DEFAULT 0,  -- 1 = started from scratch: shows its own cards only, none of the shared ones
    created_at TEXT    NOT NULL,
    updated_at TEXT    NOT NULL
);

-- the current text of every answer box; written automatically while typing
CREATE TABLE IF NOT EXISTS es_answers (
    version_id  INTEGER NOT NULL REFERENCES es_versions(id) ON DELETE CASCADE,
    question_id INTEGER NOT NULL REFERENCES es_questions(id) ON DELETE CASCADE,
    text        TEXT    NOT NULL DEFAULT '',
    updated_at  TEXT    NOT NULL,
    PRIMARY KEY (version_id, question_id)
);

-- 保存全部修改: a timestamped copy of one version's answers (data = JSON {question_id: text})
CREATE TABLE IF NOT EXISTS es_snapshots (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    version_id INTEGER NOT NULL REFERENCES es_versions(id) ON DELETE CASCADE,
    note       TEXT    NOT NULL DEFAULT '',
    data       TEXT    NOT NULL,
    created_at TEXT    NOT NULL
);

-- 其他资料 of the entry sheet page (成绩证明、证件照、简历 PDF, …): images, videos and documents not tied to any offer;
-- the file itself is IMAGES_DIR / filename, like the offer images
CREATE TABLE IF NOT EXISTS es_files (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    filename   TEXT    NOT NULL,
    name       TEXT    NOT NULL DEFAULT '',  -- original file name, as uploaded
    mime       TEXT    NOT NULL,
    size       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL
);

-- AI 分析 of a 其他资料 file (media.py, source "es"): the same columns as media_analyses
CREATE TABLE IF NOT EXISTS es_file_analyses (
    file_id       INTEGER PRIMARY KEY REFERENCES es_files(id) ON DELETE CASCADE,
    transcript    TEXT,
    language      TEXT    NOT NULL DEFAULT '',
    duration      REAL,
    whisper_model TEXT    NOT NULL DEFAULT '',
    result        TEXT,
    model         TEXT    NOT NULL DEFAULT '',
    error         TEXT,
    created_at    TEXT    NOT NULL,
    review        TEXT,
    review_model  TEXT    NOT NULL DEFAULT '',
    review_error  TEXT,
    review_at     TEXT
);

-- 询问 AI of the offer detail page (offer_chat.py): the conversations of an offer (the list on the left), titled by their
-- first question; updated_at = the last question, which orders the list
CREATE TABLE IF NOT EXISTS offer_chat_threads (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id   INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    title      TEXT    NOT NULL,
    created_at TEXT    NOT NULL,
    updated_at TEXT    NOT NULL
);

-- the questions (role 'user') and the AI's answers ('assistant', Markdown) of a conversation
CREATE TABLE IF NOT EXISTS offer_chats (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id   INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    thread_id  INTEGER REFERENCES offer_chat_threads(id) ON DELETE CASCADE,
    role       TEXT    NOT NULL,
    content    TEXT    NOT NULL,
    model      TEXT    NOT NULL DEFAULT '',  -- the model that answered
    created_at TEXT    NOT NULL
);

-- the images and documents sent with a question of 询问 AI; the files are in IMAGES_DIR like the offer's own
CREATE TABLE IF NOT EXISTS offer_chat_files (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id    INTEGER NOT NULL REFERENCES offer_chats(id) ON DELETE CASCADE,
    name       TEXT    NOT NULL DEFAULT '',
    mime       TEXT    NOT NULL,
    size       INTEGER NOT NULL,
    filename   TEXT    NOT NULL,
    text       TEXT    NOT NULL DEFAULT '',  -- a document's text, read once when it is sent
    created_at TEXT    NOT NULL
);

-- the 询问 AI page (global_chat.py): conversations about the whole job hunt, not one company; the same three tables as
-- above without the offer
CREATE TABLE IF NOT EXISTS global_chat_threads (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    created_at TEXT    NOT NULL,
    updated_at TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS global_chats (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id  INTEGER NOT NULL REFERENCES global_chat_threads(id) ON DELETE CASCADE,
    role       TEXT    NOT NULL,
    content    TEXT    NOT NULL,
    model      TEXT    NOT NULL DEFAULT '',
    created_at TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS global_chat_files (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id    INTEGER NOT NULL REFERENCES global_chats(id) ON DELETE CASCADE,
    name       TEXT    NOT NULL DEFAULT '',
    mime       TEXT    NOT NULL,
    size       INTEGER NOT NULL,
    filename   TEXT    NOT NULL,
    text       TEXT    NOT NULL DEFAULT '',
    created_at TEXT    NOT NULL
);

-- 日程: planned appointments of an offer (面试, 说明会, …); shown on the calendar page and reminded remind_minutes before
CREATE TABLE IF NOT EXISTS schedules (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id       INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    type           TEXT    NOT NULL DEFAULT 'interview',
    title          TEXT    NOT NULL,
    start_at       TEXT    NOT NULL,          -- local time, YYYY-MM-DDTHH:MM:SS (00:00:00 when all_day)
    end_at         TEXT,
    all_day        INTEGER NOT NULL DEFAULT 0,
    due            INTEGER NOT NULL DEFAULT 0,  -- 截止日程: start_at is the day of the deadline (always all_day), no end
    location       TEXT    NOT NULL DEFAULT '',
    url            TEXT    NOT NULL DEFAULT '',  -- online meeting link
    note           TEXT    NOT NULL DEFAULT '',
    remind_minutes INTEGER,                   -- NULL = no reminder
    done           INTEGER NOT NULL DEFAULT 0,
    created_at     TEXT    NOT NULL,
    updated_at     TEXT    NOT NULL
);

-- 不能参加的日子: days the user marked on the calendar page as not free for 就活 (an exam, a trip, ...); the AI keeps
-- clear of them when it writes a reply offering dates
CREATE TABLE IF NOT EXISTS unavailable_days (
    date       TEXT PRIMARY KEY,               -- YYYY-MM-DD
    note       TEXT NOT NULL DEFAULT '',       -- why, e.g. 期末考试
    created_at TEXT NOT NULL
);

-- 回复 / 写邮件: mails and messages the user confirmed (an AI reply, or a mail written on the mail page) that wait for their
-- time, are being sent, or are done; and saved drafts. A mail goes out through Gmail SMTP, a message through the site's own
-- chat (Chrome). Deleting a waiting row cancels it. The table is OUTBOX_TABLE (rebuilt by init_db when offer_id was NOT NULL).
-- AI 分析 of an offer's messages and mails (the 消息 and 邮件 tabs show the same one): the latest one of each offer (a new analysis
-- replaces it). result is JSON, see analyze.py; confirmed_at is when the user ticked 已确认 (NULL = not yet), which folds it on the page
CREATE TABLE IF NOT EXISTS message_analyses (
    offer_id     INTEGER PRIMARY KEY REFERENCES offers(id) ON DELETE CASCADE,
    result       TEXT NOT NULL,
    created_at   TEXT NOT NULL,
    confirmed_at TEXT
);

-- every run of the AI 分析, kept for evaluation (message_analyses holds only the latest state; eval_export.py reads this one).
-- mode: first (nothing was analyzed before) / incremental / full; input = JSON {message: [ids], mail: [ids]} handed to the AI;
-- context = what it was told besides them (what is on file, the analysis so far); prompt = a short hash of the prompt template,
-- so runs of different prompts are not mixed; answer = the AI's JSON as it came (without the マイページ password);
-- before / after = JSON {actions, schedules, waiting} around the run; changes = JSON {added, repeated, resolved, unknown}
-- (a resolved item the user took back has restored_at)
CREATE TABLE IF NOT EXISTS analysis_runs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id   INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    mode       TEXT    NOT NULL,
    model      TEXT    NOT NULL DEFAULT '',
    lang       TEXT    NOT NULL DEFAULT '',
    prompt     TEXT    NOT NULL DEFAULT '',
    ok         INTEGER NOT NULL DEFAULT 0,
    error      TEXT,                          -- JSON {code, params} when the run failed
    seconds    REAL,
    usage      TEXT,                          -- JSON token counts as the AI service reports them, or NULL
    input      TEXT    NOT NULL DEFAULT '{}',
    context    TEXT    NOT NULL DEFAULT '',
    answer     TEXT,
    before     TEXT,
    after      TEXT,
    changes    TEXT,
    started_at TEXT    NOT NULL
);

-- named groups the images of an offer are sorted into (面试资料, 宣讲会, …)
CREATE TABLE IF NOT EXISTS offer_image_groups (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id   INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    name       TEXT    NOT NULL,
    created_at TEXT    NOT NULL
);

-- images uploaded on the offer detail page; the file itself is IMAGES_DIR / filename
CREATE TABLE IF NOT EXISTS offer_images (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id   INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    group_id   INTEGER REFERENCES offer_image_groups(id) ON DELETE SET NULL,  -- NULL = 未分组
    filename   TEXT    NOT NULL,
    name       TEXT    NOT NULL DEFAULT '',  -- original file name, as uploaded
    mime       TEXT    NOT NULL,
    size       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL
);

-- 视频分析 of a video / audio file among the images (media.py): transcript is JSON [{start, end, text}] from the local speech
-- model, result JSON from the AI (NULL = not analyzed yet); error is JSON {code, params} of the last run when it failed.
-- review*: the 面试评分 of the same recording (interview.py), apart from the AI 分析: result JSON, model, error, when
CREATE TABLE IF NOT EXISTS media_analyses (
    image_id      INTEGER PRIMARY KEY REFERENCES offer_images(id) ON DELETE CASCADE,
    transcript    TEXT,
    language      TEXT    NOT NULL DEFAULT '',
    duration      REAL,
    whisper_model TEXT    NOT NULL DEFAULT '',
    result        TEXT,
    model         TEXT    NOT NULL DEFAULT '',
    error         TEXT,
    created_at    TEXT    NOT NULL,
    review        TEXT,
    review_model  TEXT    NOT NULL DEFAULT '',
    review_error  TEXT,
    review_at     TEXT
);

-- 人物像分析 of the 適性検査 screenshots of a group of the 图片 tab (persona.py), group_id 0 = 未分组: answers is JSON
-- [{no, question, answer}] merged from its pictures, result JSON from the AI, error JSON {code, params} of the last failed run
CREATE TABLE IF NOT EXISTS group_personas (
    offer_id   INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    group_id   INTEGER NOT NULL DEFAULT 0,
    answers    TEXT,
    result     TEXT,
    model      TEXT    NOT NULL DEFAULT '',
    error      TEXT,
    created_at TEXT    NOT NULL,
    PRIMARY KEY (offer_id, group_id)
);

-- 逆質問: questions to ask a company in a 面談 / interview; offer_id NULL = for any company
CREATE TABLE IF NOT EXISTS interview_questions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id   INTEGER REFERENCES offers(id) ON DELETE CASCADE,
    category   TEXT    NOT NULL DEFAULT '',
    question   TEXT    NOT NULL,
    note       TEXT    NOT NULL DEFAULT '',  -- why ask it / what to listen for / their answer
    starred    INTEGER NOT NULL DEFAULT 0,
    asked      INTEGER NOT NULL DEFAULT 0,  -- already asked (ticked off in the offer's 要问的事 card)
    created_at TEXT    NOT NULL,
    updated_at TEXT    NOT NULL
);

-- 邮件: mails read from Gmail over IMAP. A mail is in one of three states: assigned (offer_id), ignored, or neither (待分配)
CREATE TABLE IF NOT EXISTS emails (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id  TEXT    NOT NULL UNIQUE,       -- Message-ID header: a mail is stored once however often it is fetched
    offer_id    INTEGER REFERENCES offers(id) ON DELETE SET NULL,
    assigned_by TEXT    NOT NULL DEFAULT '',   -- 'auto' = put there by the matcher, 'manual' = decided by hand (never touched again), '' = undecided
    ignored     INTEGER NOT NULL DEFAULT 0,    -- 1 = not about any company; hidden from 待分配
    excluded    INTEGER NOT NULL DEFAULT 0,    -- 1 = from an excluded sender (mail_excluded): only the 已剔除 tab shows it; always without a company
    unread      INTEGER NOT NULL DEFAULT 0,    -- 1 = stored by a fetch after the first one and not opened yet; what the first fetch stored is read
    sent        INTEGER NOT NULL DEFAULT 0,    -- 1 = sent from this app (the 已发送 tab); never excluded
    archived    INTEGER NOT NULL DEFAULT 0,    -- 1 = out of the Gmail inbox (归档 here or in Gmail); kept in step by gmail_sync.py
    gm_id       TEXT,                          -- Gmail's own id of the mail (X-GM-MSGID), the same in every folder; NULL = not known yet
    gm_seen     INTEGER,                       -- 已读 in Gmail at the last sync (NULL = not known): unread differing from it is sent to Gmail
    gm_inbox    INTEGER,                       -- in the Gmail inbox at the last sync (NULL = not known): the same for archived
    gm_label    TEXT    NOT NULL DEFAULT '',   -- the company label put on it in Gmail ('<company>')
    sender_name TEXT    NOT NULL DEFAULT '',
    sender_addr TEXT    NOT NULL DEFAULT '',   -- lower case
    to_addr     TEXT    NOT NULL DEFAULT '',   -- To / Cc / Bcc headers as written ('Name <a@b>, c@d'); Bcc only of a sent mail
    cc_addr     TEXT    NOT NULL DEFAULT '',
    bcc_addr    TEXT    NOT NULL DEFAULT '',
    attachments TEXT    NOT NULL DEFAULT '',   -- JSON [{name, size}] of the attached files ('' = none); the files stay in Gmail
    reply_to    TEXT,                          -- Reply-To header ('' = none): where an answer goes; NULL = not read yet (mail_reply.with_headers)
    refs        TEXT,                          -- References (else In-Reply-To) header: the thread a reply continues; NULL = not read yet
    subject     TEXT    NOT NULL DEFAULT '',
    body        TEXT    NOT NULL DEFAULT '',   -- plain text (HTML mails are converted)
    sent_at     TEXT,                          -- local time, YYYY-MM-DDTHH:MM:SS
    fetched_at  TEXT    NOT NULL
);

-- 写信习惯: what the AI wrote and what the user actually sent instead (and the changes they asked of the AI), which the AI
-- learns the user's way of writing from (mail_style.py); learned = 1 once a learning run read it
CREATE TABLE IF NOT EXISTS reply_samples (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id   INTEGER REFERENCES offers(id) ON DELETE SET NULL,
    kind       TEXT    NOT NULL,              -- 'mail' | 'message'
    ai_draft   TEXT    NOT NULL,
    tunes      TEXT    NOT NULL DEFAULT '[]', -- JSON: the 微调 requests, in order
    final      TEXT    NOT NULL,
    learned    INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL
);

-- mails deleted here that still have to be moved to the Gmail trash (gmail_sync.py), and are not fetched again meanwhile
CREATE TABLE IF NOT EXISTS gmail_trash (
    message_id TEXT PRIMARY KEY,
    gm_id      TEXT,
    created_at TEXT NOT NULL
);

-- 剔除的发件人: their mails (stored ones and later ones) are flagged emails.excluded and shown only under 已剔除; removing the
-- sender from here flags them back. Mails the user assigned to a company by hand are exempt.
CREATE TABLE IF NOT EXISTS mail_excluded (
    pattern    TEXT PRIMARY KEY,   -- 'name@host' = that address, '@host' = that domain and its subdomains; lower case
    created_at TEXT NOT NULL
);

-- 定时同步: a site sync that starts by itself (sync_tasks.py); times are local
CREATE TABLE IF NOT EXISTS sync_tasks (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    source           TEXT    NOT NULL,              -- key of sync.JOBS
    mode             TEXT    NOT NULL,              -- 'interval' = every interval_minutes, 'daily' = every day at daily_time
    interval_minutes INTEGER,
    daily_time       TEXT,                          -- HH:MM
    enabled          INTEGER NOT NULL DEFAULT 1,
    last_run_at      TEXT,                          -- YYYY-MM-DDTHH:MM:SS; NULL = never ran
    armed_at         TEXT    NOT NULL               -- counting starts here: set on creation, re-enabling and schedule changes
);

-- 日历同步 (calsync): which 日程 is which event of the connected Google / iCloud calendar, and the state both had at the
-- last sync (remote etag, the schedule's updated_at). No foreign key: a link left by a deleted schedule makes the next sync
-- delete its event in the calendar.
CREATE TABLE IF NOT EXISTS calendar_links (
    provider       TEXT    NOT NULL,              -- google / icloud
    schedule_id    INTEGER NOT NULL,
    remote_id      TEXT    NOT NULL,              -- Google event id / CalDAV object URL
    etag           TEXT    NOT NULL DEFAULT '',
    remote_updated TEXT,                          -- the event's last change, local time
    local_updated  TEXT    NOT NULL DEFAULT '',   -- schedules.updated_at when last synced
    synced_at      TEXT    NOT NULL,
    PRIMARY KEY (provider, schedule_id)
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_calendar_links_remote ON calendar_links(provider, remote_id);

CREATE INDEX IF NOT EXISTS idx_emails_offer ON emails(offer_id, sent_at);
CREATE INDEX IF NOT EXISTS idx_emails_sent ON emails(sent_at);
CREATE INDEX IF NOT EXISTS idx_offer_images ON offer_images(offer_id, id);
CREATE INDEX IF NOT EXISTS idx_offer_chat_threads ON offer_chat_threads(offer_id, updated_at);
CREATE INDEX IF NOT EXISTS idx_offer_chat_files ON offer_chat_files(chat_id);
CREATE INDEX IF NOT EXISTS idx_global_chats_thread ON global_chats(thread_id, id);
CREATE INDEX IF NOT EXISTS idx_global_chat_files ON global_chat_files(chat_id);
CREATE INDEX IF NOT EXISTS idx_offers_status ON offers(status);
CREATE INDEX IF NOT EXISTS idx_schedules_start ON schedules(start_at);
CREATE INDEX IF NOT EXISTS idx_schedules_offer ON schedules(offer_id, start_at);
CREATE INDEX IF NOT EXISTS idx_events_offer ON events(offer_id, happened_at);
CREATE INDEX IF NOT EXISTS idx_postings_offer ON job_postings(offer_id);
CREATE INDEX IF NOT EXISTS idx_messages_offer ON messages(offer_id, sent_at);
CREATE INDEX IF NOT EXISTS idx_es_questions_sheet ON es_questions(sheet_id, position);
CREATE INDEX IF NOT EXISTS idx_es_versions_sheet ON es_versions(sheet_id);
CREATE INDEX IF NOT EXISTS idx_es_cards_sheet ON es_cards(sheet_id, position);
CREATE INDEX IF NOT EXISTS idx_es_versions_offer ON es_versions(offer_id);
CREATE INDEX IF NOT EXISTS idx_es_snapshots ON es_snapshots(version_id, id);
CREATE INDEX IF NOT EXISTS idx_research_runs_company ON research_runs(company, id);
CREATE INDEX IF NOT EXISTS idx_analysis_runs_offer ON analysis_runs(offer_id, id);
CREATE INDEX IF NOT EXISTS idx_outbox_due ON outbox(status, send_at);
CREATE INDEX IF NOT EXISTS idx_outbox_offer ON outbox(offer_id, id);
"""


# columns added after the first release: (name, definition)
MIGRATIONS = [
    ("external_source", "TEXT"),
    ("external_id", "TEXT"),
    ("external_status", "TEXT NOT NULL DEFAULT ''"),
    ("postings_checked_at", "TEXT"),  # when the site's 募集要項 list was last read; set -> skipped on sync
    ("messages_synced_at", "TEXT"),   # when the message thread was last read
    ("favorite", "INTEGER NOT NULL DEFAULT 0"),  # old 关注 flag, superseded by interest
    ("next_action_note", "TEXT NOT NULL DEFAULT ''"),  # 备注 of the 下一步行动
    ("next_action_type", "TEXT NOT NULL DEFAULT ''"),  # its record type, typed freely (面试 / 笔试 / ...)
    ("mypage_url", "TEXT NOT NULL DEFAULT ''"),       # 会社マイページ: the company's own applicant site
    ("mypage_account", "TEXT NOT NULL DEFAULT ''"),   # its login id / email
    ("mypage_password", "TEXT NOT NULL DEFAULT ''"),  # stored as typed, like the sync logins
    ("interest", "TEXT NOT NULL DEFAULT ''"),  # 公司性质: want (想去) / follow (关注) / practice (练手) / '' unset
    ("logo", "TEXT NOT NULL DEFAULT ''"),      # the company's logo address as the sync site gives it (see logos.py)
]


# es_questions columns added after the first ES release: (name, definition)
ES_QUESTION_MIGRATIONS = [
    ("kind", "TEXT NOT NULL DEFAULT 'textarea'"),
    ("grp", "TEXT NOT NULL DEFAULT ''"),
    ("options", "TEXT NOT NULL DEFAULT '[]'"),
    ("std", "TEXT NOT NULL DEFAULT ''"),
    ("card_id", "INTEGER REFERENCES es_cards(id) ON DELETE CASCADE"),
]

# events columns added later: system events store a code (events.*) + params instead of Chinese text
EVENT_MIGRATIONS = [
    ("title_code", "TEXT"),
    ("title_params", "TEXT"),  # JSON object, or NULL
]

REVIEW_MIGRATIONS = [  # media_analyses and es_file_analyses
    ("review", "TEXT"),
    ("review_model", "TEXT NOT NULL DEFAULT ''"),
    ("review_error", "TEXT"),
    ("review_at", "TEXT"),
]


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def add_event(db: sqlite3.Connection, offer_id: int, type_: str, title: str, happened_at: str, note: str = "") -> None:
    db.execute(
        "INSERT INTO events (offer_id, type, title, happened_at, note, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (offer_id, type_, title, happened_at, note, now_iso()),
    )


def add_coded_event(db: sqlite3.Connection, offer_id: int, type_: str, code: str, happened_at: str, params: dict | None = None,
                    note: str = "") -> None:
    """System event: the title is a code (events.* / sync.*) translated by the frontend; title keeps the code so it is never empty."""
    db.execute(
        "INSERT INTO events (offer_id, type, title, title_code, title_params, happened_at, note, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (offer_id, type_, code, code, json.dumps(params, ensure_ascii=False) if params is not None else None,
         happened_at, note, now_iso()),
    )


def event_dict(row) -> dict:
    """An events row as the API returns it: title_params decoded to an object (or null)."""
    out = dict(row)
    out["title_params"] = json.loads(out["title_params"]) if out.get("title_params") else None
    return out


UPDATE_CHECKS = (0, 1440, 4320, 10080)  # 自动检查更新 choices in minutes (schemas.SettingsPatch.update_check)

DEFAULT_SETTINGS = {
    "locale": None,  # zh / en / ja: the AI output language, picked on the first-run screen (POST /api/setup) and changed on the
    # settings page; None = not set up. The interface language is separate (browser-local, switchable in settings).
    "degree": "master",  # bachelor / master / doctor — picks the matching 初任給 row when syncing salaries
    "ai_provider": "deepseek",  # deepseek / chatgpt / qwen: the AI every chat call goes to (llm.py); settings page picks it
    "deepseek_model": os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),  # model of each provider; settings page picks it
    "chatgpt_model": "gpt-6.1-terra",
    "qwen_model": "",  # whatever the user's own server serves: picked from its model list
    "benchmark_company": "",  # the most wanted company (typed in): its research total counts as 100, the others relative to it
    "whisper_model": "small",  # local speech model that transcribes uploaded videos (media.py); the settings page has no picker, so it stays small
    "auto_analyze": False,  # 自动 AI 分析: new messages and mails are analyzed by themselves (auto_ai.py)
    "auto_research": False,  # 自动背调: companies added from now on are researched by themselves (auto_ai.py)
    "update_check": 1440,  # 自动检查更新: minutes between looks for a new version on git (1, 3 or 7 days), 0 = off (system.py);
    # it only tells, the update itself waits for the user — unless auto_update is on
    "auto_update": False,  # 自动更新: what 自动检查更新 finds is installed at once, and the backend restarts (system.py)
    "allow_remote": False,  # 允许其他设备访问: the page server (vite, port 10010) also answers other devices of the network;
    # off = only this computer (frontend/accessGuard.js asks GET /api/system/access)
    "mail_from_name": "",  # the name sent mail shows with the Gmail address; '' = the 氏名 of the エントリーシート (mail_reply.py)
    "mail_signature": "",  # 签名: put under the text of every mail written here, as Gmail does ('' = none)
    "undo_seconds": 5,  # 撤销发送: a mail sent "now" waits this long, so it can still be taken back (Gmail: 5 / 10 / 20 / 30)
    "gmail_sync": True,  # 已读 / 归档 / 删除 done here reach Gmail, and the ones done in Gmail come here (gmail_sync.py)
    "gmail_labels": True,  # a mail assigned to a company gets the Gmail label '<company>'
    "mail_style": "",  # 写信习惯: rules the AI follows when it writes for the user, one per line (learned, editable)
    "mail_style_auto": True,  # the rules are learned again by themselves as the user sends mail (mail_style.py)
    "withdraw_topics": [],  # the user's own 辞退主题 for the AI message of 承認の取り消し, beside the built-in ones (SiteOfferActions.vue)
}
UNDO_CHOICES = (0, 5, 10, 20, 30)


def get_settings(db: sqlite3.Connection) -> dict:
    stored = {r["key"]: json.loads(r["value"]) for r in db.execute("SELECT key, value FROM settings")}
    out = {**DEFAULT_SETTINGS, **{k: v for k, v in stored.items() if k in DEFAULT_SETTINGS}}
    if out["ai_provider"] not in ("deepseek", "chatgpt", "qwen"):  # Gemini was dropped: whoever had it picked is on DeepSeek again
        out["ai_provider"] = DEFAULT_SETTINGS["ai_provider"]
    if out["update_check"] not in UPDATE_CHECKS:  # the old 1 / 6 hour choices are gone: they check daily now
        out["update_check"] = DEFAULT_SETTINGS["update_check"] if out["update_check"] else 0
    return out


def save_settings(db: sqlite3.Connection, values: dict) -> None:
    for key, value in values.items():
        db.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, json.dumps(value, ensure_ascii=False)),
        )


def read_legacy_entry_sheets(conn: sqlite3.Connection):
    """First ES release stored one company per sheet with answers inline; read it out and drop the old tables."""
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(entry_sheets)")}
    if "company" not in cols:
        return None
    sheets = [dict(r) for r in conn.execute("SELECT * FROM entry_sheets ORDER BY id")]
    questions = [dict(r) for r in conn.execute("SELECT * FROM es_questions ORDER BY sheet_id, position, id")]
    conn.execute("DROP TABLE es_questions")
    conn.execute("DROP TABLE entry_sheets")
    return sheets, questions


def import_legacy_entry_sheets(conn: sqlite3.Connection, legacy) -> None:
    """Each old sheet becomes a sheet with one version named after the company; its answers become iteration 1."""
    sheets, questions = legacy
    for s in sheets:
        title = s["company"] + (f"（{s['position']}）" if s["position"] else "")
        sheet_id = conn.execute(
            "INSERT INTO entry_sheets (title, name, university, faculty, graduation, contact, created_at, updated_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (title, s["name"], s["university"], s["faculty"], s["graduation"], s["contact"], s["created_at"], s["updated_at"]),
        ).lastrowid
        version_id = conn.execute(
            "INSERT INTO es_versions (sheet_id, name, offer_id, status, deadline, created_at, updated_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (sheet_id, s["company"], s["offer_id"], s["status"], s["deadline"], s["created_at"], s["updated_at"]),
        ).lastrowid
        for pos, q in enumerate(x for x in questions if x["sheet_id"] == s["id"]):
            question_id = conn.execute(
                "INSERT INTO es_questions (sheet_id, position, question) VALUES (?, ?, ?)",
                (sheet_id, pos, q["question"]),
            ).lastrowid
            if q["answer"]:
                conn.execute(
                    "INSERT INTO es_answers (version_id, question_id, text, updated_at) VALUES (?, ?, ?, ?)",
                    (version_id, question_id, q["answer"], s["updated_at"]),
                )


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn



def rebuild_outbox(conn: sqlite3.Connection) -> None:
    """Brings an outbox table of an earlier release to OUTBOX_TABLE: SQLite cannot drop the NOT NULL of offer_id (a mail of
    the mail page has no company) nor add columns in place of the old order, so the rows move to a new table."""
    cols = {r["name"]: r for r in conn.execute("PRAGMA table_info(outbox)")}
    want = {line.split()[0] for line in OUTBOX_TABLE.splitlines()[2:] if line.startswith("    ")}
    if not cols["offer_id"]["notnull"] and want <= set(cols):
        return
    conn.execute("ALTER TABLE outbox RENAME TO outbox_old")
    conn.executescript(OUTBOX_TABLE)
    common = ", ".join(c for c in cols if c in want)
    conn.execute(f"INSERT INTO outbox ({common}) SELECT {common} FROM outbox_old")
    conn.execute("DROP TABLE outbox_old")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_outbox_due ON outbox(status, send_at)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_outbox_offer ON outbox(offer_id, id)")

def migrate_chats(conn: sqlite3.Connection) -> None:
    """询问 AI kept one chat per offer before it had conversations: each offer's messages become one conversation."""
    if "thread_id" not in {r["name"] for r in conn.execute("PRAGMA table_info(offer_chats)")}:
        conn.execute("ALTER TABLE offer_chats ADD COLUMN thread_id INTEGER REFERENCES offer_chat_threads(id) ON DELETE CASCADE")
    for r in conn.execute("SELECT DISTINCT offer_id FROM offer_chats WHERE thread_id IS NULL").fetchall():
        first = conn.execute("SELECT content, created_at FROM offer_chats WHERE offer_id = ? AND thread_id IS NULL AND role = 'user'"
                             " ORDER BY id LIMIT 1", (r["offer_id"],)).fetchone()
        last = conn.execute("SELECT MAX(created_at) FROM offer_chats WHERE offer_id = ? AND thread_id IS NULL", (r["offer_id"],)).fetchone()[0]
        title = (first["content"] if first else "")[:80] or "…"
        thread = conn.execute("INSERT INTO offer_chat_threads (offer_id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                              (r["offer_id"], title, first["created_at"] if first else last, last)).lastrowid
        conn.execute("UPDATE offer_chats SET thread_id = ? WHERE offer_id = ? AND thread_id IS NULL", (thread, r["offer_id"]))
    conn.execute("CREATE INDEX IF NOT EXISTS idx_offer_chats_thread ON offer_chats(thread_id, id)")


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        legacy = read_legacy_entry_sheets(conn)
        had_answers = bool(conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'es_answers'").fetchone())
        conn.executescript(OUTBOX_TABLE + SCHEMA)  # the outbox first: SCHEMA indexes it
        if not had_answers and conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'es_iterations'").fetchone():
            # the previous design appended an iteration per saved box: its newest row is now the current answer.
            # The old table is left in place, unused, so no history is destroyed.
            conn.execute(
                "INSERT OR IGNORE INTO es_answers (version_id, question_id, text, updated_at)"
                " SELECT version_id, question_id, text, created_at FROM es_iterations"
                " WHERE id IN (SELECT MAX(id) FROM es_iterations GROUP BY version_id, question_id)"
            )
        if legacy:
            import_legacy_entry_sheets(conn, legacy)
        existing = {r["name"] for r in conn.execute("PRAGMA table_info(offers)")}
        for name, definition in MIGRATIONS:
            if name not in existing:
                conn.execute(f"ALTER TABLE offers ADD COLUMN {name} {definition}")
        if "interest" not in existing:
            # the old 关注 flag becomes 公司性质 = 关注
            conn.execute("UPDATE offers SET interest = 'follow' WHERE favorite = 1")
        try:  # TechOffer's company image is in the posting details stored by earlier syncs: take it over as the logo
            conn.execute(
                "UPDATE offers SET logo = (SELECT json_extract(p.data, '$.cuserImage') FROM job_postings p"
                " WHERE p.offer_id = offers.id AND json_extract(p.data, '$.cuserImage') LIKE 'http%' LIMIT 1)"
                " WHERE logo = '' AND EXISTS (SELECT 1 FROM job_postings p WHERE p.offer_id = offers.id"
                " AND json_extract(p.data, '$.cuserImage') LIKE 'http%')"
            )
        except sqlite3.OperationalError:
            pass  # an SQLite without JSON functions: the next sync fills the logos instead
        existing = {r["name"] for r in conn.execute("PRAGMA table_info(es_questions)")}
        for name, definition in ES_QUESTION_MIGRATIONS:
            if name not in existing:
                conn.execute(f"ALTER TABLE es_questions ADD COLUMN {name} {definition}")
        if "kind" not in {r["name"] for r in conn.execute("PRAGMA table_info(es_cards)")}:
            conn.execute("ALTER TABLE es_cards ADD COLUMN kind TEXT NOT NULL DEFAULT 'education'")
        if "version_id" not in {r["name"] for r in conn.execute("PRAGMA table_info(es_cards)")}:
            conn.execute("ALTER TABLE es_cards ADD COLUMN version_id INTEGER REFERENCES es_versions(id) ON DELETE CASCADE")
        if "blank" not in {r["name"] for r in conn.execute("PRAGMA table_info(es_versions)")}:
            conn.execute("ALTER TABLE es_versions ADD COLUMN blank INTEGER NOT NULL DEFAULT 0")
        existing = {r["name"] for r in conn.execute("PRAGMA table_info(events)")}
        for name, definition in EVENT_MIGRATIONS:
            if name not in existing:
                conn.execute(f"ALTER TABLE events ADD COLUMN {name} {definition}")
        rebuild_outbox(conn)
        if "excluded" not in {r["name"] for r in conn.execute("PRAGMA table_info(emails)")}:
            conn.execute("ALTER TABLE emails ADD COLUMN excluded INTEGER NOT NULL DEFAULT 0")
        if "due" not in {r["name"] for r in conn.execute("PRAGMA table_info(schedules)")}:
            conn.execute("ALTER TABLE schedules ADD COLUMN due INTEGER NOT NULL DEFAULT 0")
            conn.execute("UPDATE schedules SET due = 1, end_at = NULL WHERE type = 'deadline'")
        # a 截止日程 has a date only
        conn.execute("UPDATE schedules SET all_day = 1, start_at = substr(start_at, 1, 10) || 'T00:00:00' WHERE due = 1 AND all_day = 0")
        if "unread" not in {r["name"] for r in conn.execute("PRAGMA table_info(emails)")}:
            conn.execute("ALTER TABLE emails ADD COLUMN unread INTEGER NOT NULL DEFAULT 0")  # the mails stored so far count as read
        existing = {r["name"] for r in conn.execute("PRAGMA table_info(emails)")}
        for name in ("to_addr", "cc_addr", "bcc_addr", "attachments"):
            if name not in existing:
                conn.execute(f"ALTER TABLE emails ADD COLUMN {name} TEXT NOT NULL DEFAULT ''")
        # NULL: not known yet (reply_to / refs: read from Gmail when first answered; gm_*: at the next fetch, gmail_sync.py)
        for name, definition in (("reply_to", "TEXT"), ("refs", "TEXT"), ("gm_id", "TEXT"), ("gm_seen", "INTEGER"),
                                 ("gm_inbox", "INTEGER"), ("gm_label", "TEXT NOT NULL DEFAULT ''"),
                                 ("archived", "INTEGER NOT NULL DEFAULT 0")):
            if name not in existing:
                conn.execute(f"ALTER TABLE emails ADD COLUMN {name} {definition}")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_emails_gm ON emails(gm_id)")
        if "sent" not in existing:
            conn.execute("ALTER TABLE emails ADD COLUMN sent INTEGER NOT NULL DEFAULT 0")
            # the replies sent so far were stored with the Gmail address as their sender
            row = conn.execute("SELECT value FROM settings WHERE key = 'login_gmail_email'").fetchone()
            if row and (mine := str(json.loads(row["value"]) or "").strip().lower()):
                conn.execute("UPDATE emails SET sent = 1 WHERE sender_addr = ?", (mine,))
        if "unread" not in {r["name"] for r in conn.execute("PRAGMA table_info(messages)")}:
            conn.execute("ALTER TABLE messages ADD COLUMN unread INTEGER NOT NULL DEFAULT 0")  # the messages stored so far count as read
        migrate_chats(conn)
        if "asked" not in {r["name"] for r in conn.execute("PRAGMA table_info(interview_questions)")}:
            conn.execute("ALTER TABLE interview_questions ADD COLUMN asked INTEGER NOT NULL DEFAULT 0")
        for table in ("media_analyses", "es_file_analyses"):  # 面试评分 (interview.py)
            existing = {r["name"] for r in conn.execute(f"PRAGMA table_info({table})")}
            for name, definition in REVIEW_MIGRATIONS:
                if name not in existing:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")
        if "group_id" not in {r["name"] for r in conn.execute("PRAGMA table_info(offer_images)")}:
            conn.execute("ALTER TABLE offer_images ADD COLUMN group_id INTEGER REFERENCES offer_image_groups(id) ON DELETE SET NULL")
        # 新收到 was merged into 考虑中
        conn.execute("UPDATE offers SET status = 'reviewing' WHERE status = 'new'")
        # ES提出 was merged into 选考中
        conn.execute("UPDATE offers SET status = 'interviewing' WHERE status = 'es'")
        # 说明会/面谈 was merged into 选考中
        conn.execute("UPDATE offers SET status = 'interviewing' WHERE status = 'casual'")
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_offers_external ON offers(external_source, external_id) "
            "WHERE external_id IS NOT NULL"
        )


def get_db():
    """FastAPI dependency: one connection per request."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()
