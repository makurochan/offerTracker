"""Company background checks: web search + the DeepSeek chat API (OpenAI-compatible).

Pipeline: search the web and crawl the official site (webresearch.gather) -> DeepSeek extracts the facts
of each page -> DeepSeek writes a fixed JSON report citing the pages as [n] -> the overall score is
computed here from per-dimension scores and fixed weights, so it stays comparable across companies.
"""
import copy
import http.client
import json
import os
import re
import unicodedata
import sqlite3
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from .database import connect, get_settings, now_iso, save_settings
from .firsthand import early_turnover, message_pay, posting_bonus, posting_pay
from .llm import DEEPSEEK_SEARCH, PROVIDERS, LLMError, active_provider, current_model, ready, stream_chat
from .schemas import ACTIVE_STATUSES
from .webresearch import FOLLOWUP, SearchUnavailable, gather, gather_followup, split_division

SALARY_MARK = "【初任給・待遇】"  # header of the 初任給 note earlier syncs appended to offer notes
API_KEY_SETTING = "deepseek_api_key"  # settings-table key; kept out of get_settings(), read by key_status() for the settings page
BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
TIMEOUT = 300
EXTRACT_WORKERS = 6

# (key, label, weight, rubric for the model)
# salary is always computed (apply_salary); wlb / stability / culture are computed from METRICS when any
# metric is known and fall back to the model's score otherwise; growth / foreigner are the model's judgement.
DIMENSIONS = [
    ("salary", "薪资待遇", 25, "与日本新卒初任给相比：平均水平 7，高出 10% 以上 10，低 20% 以上 2 以下"),
    ("wlb", "工作生活平衡", 20, "月均加班 ≤15h 且年休 ≥125 天、有休取得率 ≥70% 为 9-10；加班 30h、年休 120 天左右为 7；加班 45h 以上为 3 以下"),
    ("stability", "经营稳定性", 20, "大型上市企业或大集团子公司、长期盈利、离职率低为 9-10；稳定盈利的中坚企业 7；一般 5；亏损/初创 3 以下"),
    ("growth", "前景与个人成长", 15, "行业头部且研修与晋升体系完善为 8-10；稳定成长、有体系化研修 7；一般 5；衰退行业或缺乏培训 3 以下"),
    ("culture", "口碑与企业文化", 15, "口碑评分 4.0 以上、无劳务纠纷为 9-10；3.5 左右 7-8；3.0 左右 5；有黑企业传闻 3 以下"),
    ("foreigner", "外国人友好度", 5, "外籍员工多、有英文/中文环境、签证支持完善为 9-10；有外籍录用实绩的一般日企 5；"
                                     "资料明确写了不录用外籍或无实绩 2；资料里根本没提到外籍员工时写 null"),
]
DIMENSION_LABELS = {k: label for k, label, _, _ in DIMENSIONS}
WEIGHTS = {k: w for k, _, w, _ in DIMENSIONS}

# (group label, [(key, label, what to write)])
EMPLOYMENT_GROUPS = [
    ("薪资构成", [
        ("monthly_salary", "月薪 / 初任给", "按学历列出总额，标明求职者学历对应的那一档"),
        ("salary_breakdown", "基本给 + 固定残業代", "基本给多少、固定残業代多少对应几小时、超出部分是否另付"),
        ("bonus", "赏与", "年几次、哪几个月、合计约几个月分（按基本给还是月薪算）、是否有决算赏与；写不出月数就写未知"),
        ("raise", "昇给", "年几次、几月、平均幅度"),
        ("allowances", "各种手当", "通勤、家族、资格、地域等津贴及金额"),
        ("avg_annual_salary", "全公司平均年收", "平均年收及出处年份"),
    ]),
    ("工作时间与休假", [
        ("work_hours", "工作时间 / 弹性 / 远程", "上下班时间、休息时间、フレックス、远程制度"),
        ("overtime", "月平均加班", "实际月平均加班时长与出处"),
        ("annual_holidays", "年间休日", "天数与休日构成（完全周休二日、长假等）"),
        ("paid_leave", "有给休假", "首年付与天数、平均取得天数或取得率"),
        ("family_leave", "产休 / 育休", "制度与取得率（男女分开写）"),
    ]),
    ("福利制度", [
        ("retirement", "退职金 / 企业年金", "退职金制度、DB/DC 企业年金"),
        ("insurance", "社会保险", "社保完备情况、健保组合等"),
        ("training", "研修 / 资格支援", "新人研修期间与内容、资格取得补助"),
        ("other_benefits", "其他福利", "财形、持株会、奖学金返还支援、食堂等"),
    ]),
    ("人员结构", [
        ("avg_age", "平均年龄", ""),
        ("tenure", "平均勤续年数", ""),
        ("turnover", "离职率", "3 年内离职率或整体离职率"),
        ("hiring", "招聘人数", "本职种/全公司的招聘人数与往年实绩"),
        ("foreign_staff", "外籍员工", "外籍员工人数与比例、签证支持"),
    ]),
    ("晋升空间", [
        ("promotion_system", "评价与晋升制度", "等级/职级体系、评价周期、晋升考核方式、管理与专家双轨、社内公募"),
        ("promotion_speed", "晋升速度", "新卒几年升主任/リーダー/管理职、管理职平均年龄、最年少管理职、管理职比例与女性管理职比例"),
        ("promotion_reviews", "口碑中的晋升机会", "员工对晋升机会、年功序列还是成果主义、上升空间的评价，注明「口碑」"),
    ]),
]

# a missing / expired key or login: every later call would fail the same way, so a run stops instead of skipping pages
FATAL_CODES = {"research.no_api_key", "research.llm_not_logged_in", "research.llm_login_expired",
               "research.gemini_project_required", "research.qwen_not_configured", "research.qwen_no_model"}

# codes the frontend translates (meta): the Chinese labels above only appear inside the prompts
GROUP_CODES = {
    "薪资构成": "research.group_salary",
    "工作时间与休假": "research.group_work_time",
    "福利制度": "research.group_welfare",
    "人员结构": "research.group_staff",
    "晋升空间": "research.group_career",
}

# numbers behind the money cards and the salary score; yen, monthly unless noted
PAY_FIELDS = {
    "monthly_total": "月薪总额（含固定残業代）",
    "base_salary": "基本给",
    "allowances": "新卒全员每月固定支付的手当合计（不含固定残業代、通勤费、住宅手当）",
    "fixed_overtime_pay": "固定残業代",
    "fixed_overtime_hours": "固定残業代对应小时数",
    "bonus_times": "赏与每年次数",
    "bonus_months": "赏与每年合计月数（以基本给计；只写官网或新卒招聘原文写明的实际月数，中途招聘、口碑、推算一律写 null）",
}
# housing support: filled only from the web pages found by search, each item must cite them
HOUSING_FIELDS = [
    ("company_housing", "社宅 / 寮 / 借上社宅", "有无、自付额、入住条件（单身/转勤者/新人）、可住年限"),
    ("housing_allowance", "住宅手当 / 家赁补助", "每月金额、支付条件（单身/有家属/转勤者/距离）、支付年限"),
    ("relocation", "转勤 / 调动", "勤务地范围、转勤频率、新人配属方式"),
]
HOUSING_NUMBERS = {
    "allowance_amount": "新人单身可领取的住宅手当每月金额（日元数字或 null；只写官网或新卒招聘原文写明的金额）",
    "company_housing_rent": "社宅/寮每月自付额（日元数字或 null；只写官网或新卒招聘原文写明的金额）",
}
DISPATCH_TYPES = ["自社业务", "受托开发", "SES（客先常驻）", "人才派遣", "混合", "未知"]  # stored values, kept in Chinese
DISPATCH_CODES = dict(zip(DISPATCH_TYPES, [
    "research.dispatch_in_house", "research.dispatch_contracted", "research.dispatch_ses",
    "research.dispatch_staffing", "research.dispatch_mixed", "research.dispatch_unknown",
]))

# MHLW 令和7年賃金構造基本統計調査 新規学卒者の所定内給与額 (男女計; excludes overtime pay and bonus)
GRAD_BENCHMARK_SOURCE = "厚生労働省 令和7年賃金構造基本統計調査"
GRAD_BENCHMARKS = {
    "bachelor": ("大学卒", 262_300),
    "master": ("大学院卒", 299_000),
    "doctor": ("大学院卒", 299_000),
}
# the applicant's education as the prompts name it: the tier of a 初任給 table to take
DEGREE_PROMPT_LABELS = {
    "bachelor": "大学卒（学士）",
    "master": "大学院卒（修士了）",
    "doctor": "大学院卒（博士了；招聘没有单列博士时按修士那一档）",
}


def degree_label(degree: str) -> str:
    return DEGREE_PROMPT_LABELS.get(degree, DEGREE_PROMPT_LABELS["master"])
# The statistic has no bonus, so packages are compared with this many bonus months on the benchmark side
# and assumed for the offer when its bonus is unknown. A working assumption, not a statistic.
TYPICAL_BONUS_MONTHS = 4.0
# salary score = SALARY_BASELINE + (package ratio - 1) * SALARY_SCORE_SLOPE:
# the national average scores 7, +12% reaches 10, -28% reaches 0
SALARY_BASELINE = 7
SALARY_SCORE_SLOPE = 25

# Objective metrics -> 0-10 sub-scores by linear interpolation between (value, score) anchors; a dimension's
# score is the mean of its known sub-scores. Calibrated so a company at 横河レンタ・リース's level
# (年間休日 127, 残業 15.9h, 有休取得率 72%, 離職率 2%, 平均勤続 17.4年, 870人, 口コミ 3.7-4.0) totals about 90.
# key: (label, unit, dimension, anchors)
METRICS = {
    "overtime_hours": ("月均加班", "h", "wlb", [(10, 10), (20, 9), (30, 7), (45, 3), (60, 0)]),
    "annual_holidays": ("年间休日", "天", "wlb", [(100, 0), (105, 1), (110, 3), (115, 5), (120, 7), (125, 9.5), (128, 10)]),
    "paid_leave_rate": ("有休取得率", "%", "wlb", [(20, 1), (40, 4), (55, 6), (70, 9), (85, 10)]),
    "paid_leave_days": ("有休取得天数", "天", "wlb", [(5, 2), (8, 5), (10, 7), (13, 9), (16, 10)]),
    "turnover_3y": ("3年内离职率", "%", "stability", [(5, 10), (10, 9), (20, 7), (32, 5), (45, 2), (60, 0)]),
    # worked out by code (firsthand.early_turnover), never asked of the model: those hired over the last three years who
    # have left so far. They have been there about 60% of three years on average, so the turnover_3y anchors × 0.6
    "early_turnover": ("近3年新卒离职率", "%", "stability", [(3, 10), (6, 9), (12, 7), (19, 5), (27, 2), (36, 0)]),
    "turnover_rate": ("年离职率", "%", "stability", [(1, 10), (3, 9.5), (5, 8), (10, 5), (15, 3), (25, 0)]),
    "avg_tenure_years": ("平均勤续", "年", "stability", [(2, 0), (5, 4), (8, 6), (12, 8), (15, 9.5), (18, 10)]),
    "employees": ("员工数", "人", "stability", [(10, 1), (50, 3), (100, 4.5), (300, 6.5), (500, 7.5), (1000, 9), (3000, 10)]),
    "review_rating": ("口碑评分", "/5", "culture", [(2.5, 2), (3.0, 5), (3.3, 6.5), (3.5, 7.5), (3.8, 9), (4.0, 9.5), (4.3, 10)]),
}
# a metric is skipped when one of those named here is known, so the same thing is not counted twice
METRIC_PREFERRED = {"paid_leave_days": ("paid_leave_rate",), "early_turnover": ("turnover_3y",),
                    "turnover_rate": ("turnover_3y", "early_turnover")}
METRIC_HINTS = {
    "overtime_hours": "实际月平均加班小时数",
    "annual_holidays": "年间休日天数",
    "paid_leave_rate": "有给休假取得率（百分比数字）",
    "paid_leave_days": "有给休假平均取得天数",
    "turnover_3y": "新卒 3 年内离职率（百分比数字）",
    "turnover_rate": "年离职率（百分比数字）",
    "avg_tenure_years": "平均勤续年数",
    "employees": "员工数（单体优先）",
    "review_rating": "员工口碑的公司整体综合评分（5 分制）：优先用 OpenWork 的公司整体评分（不是某一位回答者的「回答者による総合評価」）；"
                     "找不到 OpenWork 时才用就活会議 / ONE CAREER 等，source 里写明网站名",
}
# where a number was taken from, best first (apply_sources). The company's own site comes before everything else; the last
# three only stand in, so that a company that publishes no 初任給 still gets a score: marked as reference on the page
PAY_TIERS = ("official", "posting", "web", "message", "midcareer", "review")
REFERENCE_TIERS = {"message", "midcareer", "review"}
GRADES = [(90, "S"), (80, "A"), (65, "B"), (50, "C"), (0, "D")]
BASIC_FIELDS = [
    ("founded", "成立"),
    ("headquarters", "总部"),
    ("employees", "员工数"),
    ("capital", "资本金"),
    ("listing", "上市情况"),
    ("industry", "行业"),
    ("website", "官网"),
]

# The report's user-facing text follows the request language (Accept-Language). Keys, enum values and the
# Chinese dispatch labels are never translated: the code reads them back.
RESULT_WORDS = {
    "zh": {"not_found": "未找到", "unknown": "未知", "reference": "仅供参考"},
    "en": {"not_found": "Not found", "unknown": "Unknown", "reference": "for reference only"},
    "ja": {"not_found": "見つからず", "unknown": "不明", "reference": "参考値"},
}
# how the report cites the first-hand material (posting, message, mail, video), in the report's language;
# FIRST_HAND_LABELS recognizes the first three in every language
CITE_LABELS = {
    "zh": ("（募集要项）", "（消息）", "（邮件）", "（视频）"),
    "en": ("(posting)", "(message)", "(mail)", "(video)"),
    "ja": ("（募集要項）", "（メッセージ）", "（メール）", "（動画）"),
}
OUTPUT_RULES = {
    "zh": "全部用简体中文回答，只输出一个 JSON 对象，不要输出其它内容。",
    "en": "Write every user-facing string in English (write 'Not found' and 'Unknown' where the rules above say 未找到 and 未知). Keep the JSON keys, the official company name in Japanese, and every enumerated value exactly as specified (dispatch.type uses the Chinese labels above). Output one JSON object only, nothing else.",
    "ja": "利用者に表示される文字列はすべて日本語で書いてください（上の規則で「未找到」「未知」とある箇所は「見つからず」「不明」）。JSON のキー、正式な会社名、指定された列挙値（dispatch.type は上に示した中国語のラベル）はそのまま使ってください。JSON オブジェクトを 1 つだけ出力し、それ以外は出力しないでください。",
}

SYSTEM_PROMPT = """你是一名熟悉日本就职/转职市场的企业调查分析师，帮助求职者对发来 Offer 的公司做背景调查。
要求：
- 资料来源有这几类：一手资料「募集要项」「企业消息」（招聘平台站内消息）「企业邮件」「公司视频」（说明会等视频的语音识别文字稿经 AI 总结，专有名词和数字可能听错），以及「网络资料 [n]」（联网搜索抓取的网页摘录，n 是来源编号；标了「仅搜索摘要」的来源不是网页原文，而是搜索 AI 对该网页的转述，可信度较低）。
- 同一项数据有几个来源时，一律以公司官网（标「官网」的来源，包括官网的采用页）为准；官网没有的，才依次用新卒招聘页、其他网站。官网和别处的数字不一致时，数字填官网的，文字里写出另一个数字和来源。
- pay 里的数字只能依据网络资料；网络资料里没有就写 null，不要把募集要项或企业消息里的金额填进 pay（程序会另外读取）。monthly_salary、salary_breakdown、bonus 等文字：网络资料里有就写并带 [n]，网络资料里没有而募集要项或企业消息里有的，照写并注明「{cite_posting}」「{cite_message}」，都没有才写「{unknown}」。
- 新卒招聘写的金额是区间或「一例」（如「月給 約26万円〜34万円」）时，pay 里填下限（260000），文字里写出完整区间；招聘没有按学历分档时，这个金额就适用于所有学历，照填，不要因为是区间、示例或没分学历就写 null。
- 求职者的学历是「{degree}」。初任给按学历分档时，pay 里的月薪总额、基本给等只取「{degree}」那一档的金额，不要取大学卒或其他学历的金额；monthly_salary 里列出各档，并写明哪一档对应「{degree}」。
- 就职信息（薪资以外）、metrics 优先依据这些资料逐项填写；引用网络资料时在句末写来源编号，如「年 2 回，合计 4.5 个月分 [3][7]」，引用一手资料写「{cite_posting}」「{cite_message}」「{cite_mail}」「{cite_video}」；视频里的数字只能作参考，不要作为 metrics 的唯一依据。
- 官网没有的项目，新卒采用数据（Mynavi、リクナビ、しょくばらぼ）优先于中途/口碑；口碑里的数字注明「口碑」，多条口碑说法不一时写范围。
- housing（住房支援）只能依据网络资料，每一项必须带 [n]；网络资料里没有就写「{not_found}」，绝对不要凭印象或募集要项以外的推测填写。
- 资料里没有的内容只陈述你有把握的事实；不确定就写「{unknown}」（pay 里写 null），绝对不要编造数字、新闻或评价。
- 数字要具体、带单位与年份，例如「年 2 回（6 月、12 月），合计 4.5 个月分 [2]」「约 620 万日元（2024 年有价证券报告书）」；推算得出的写「（推算）」并给出算式。
- dispatch：判断这家公司对新人的实际工作形态。人才派遣 = 以劳动者派遣为主业、新人被派往客户公司；SES = 客先常驻的准委任技术服务；受托开发 = 在自社承接客户项目；自社业务 = 自社产品/服务/制造/销售。持有派遣许可（派xx-xxxxxx）但主业不是派遣的不算派遣，要写清楚。依据要带 [n]。
- 就职信息每一项都尽量写满细节（金额、次数、条件、期限），不要只写「有」。
- 如果公司名有多家同名公司，结合职位、地点等信息判断，并在 summary 里说明你判断的是哪一家。{division_rule}
- metrics 里只填有出处的数字（募集要项、采用页面、有价证券报告书、口碑网站等），每一项写 value 和 source：source 写来源编号 [n] 或「{cite_posting}」「{cite_message}」「{cite_mail}」，数字必须是那个来源原文里写着的；不知道就 value 写 null，不要估算、不要换算；口碑评分取口碑网站写明的综合评分（5 分制），并在 source 里写是哪个网站的 [n]。程序会到来源原文里核对每个数字，对不上的不计分。
- new_grad_hires：资料里有按年度的「新卒採用者数・離職者数」（青少年雇用情报、マイナビ的「過去3年間の新卒採用者数・離職者数・定着率」等）时逐年照抄，两个数都写明了的年度才写（「-」「未掲載」不算 0）；没有写空数组。离职率由程序计算，不要自己算。
- pay 里的数字也会到网页原文里核对：只写网页上照写的金额（区间填下限），不要自己加减换算。
- 评分为 0-10 的数字，严格按每个维度给出的评分标准打分；完全没有依据时 score 写 null（不计入总分），不要默认给 5；理由一句话，具体。
- {output_rule}"""


# An offer may come from a division (webresearch.split_division): a page about the legal entity or another division of it
# is kept with relation "legal", and what the report takes from it is marked as reference (mark_reference).
DIVISION_RULE = """
- 这家公司是法人「{legal}」内部的事业部「{division}」，不是独立法人。标了「同一法人」的来源讲的是法人整体或其他事业部：
  - 事业部自己有数据的项目只用事业部自己的；事业部没有公开的项目（初任给、赏与、手当、住房、昇给、加班、离职率、平均勤续、口碑评分、晋升等）用同一法人的数据填写，不要写「{unknown}」，并在文字里写明是谁的数据，加上「{reference}」，例如「同一法人〇〇社 2025 年度实绩：修士 235,000 日元（{reference}）[n]」。
  - pay 和 metrics 同样可以填同一法人的数字（employees 除外，只填事业部自己的）。几个事业部的数字不同时，取年度最新、与这个职位最接近的新卒职种那一个，文字里把其他的也列出来。
  - summary 里用一句话说明哪些数据来自同一法人、不是这个事业部公布的。
  - dispatch 只按这个事业部自己的工作形态判断，其他事业部的派遣 / SES 业务只在 evidence 里提一句。"""


def division_rule(company: str, words: dict) -> str:
    split = split_division(company)
    return DIVISION_RULE.format(legal=split[0], division=split[1], **words) if split else ""


# page kinds the extractor picks from; the Chinese labels are the tags shown to the model
PAGE_TYPES = {"official": "官网", "recruit": "新卒招聘", "midcareer": "中途招聘", "review": "口碑",
              "news": "新闻", "database": "数据库", "other": "其他"}

EXTRACT_SCOPE = "只提取这个网页上明确写出的、关于「{company}」本身的事实；同集团其他公司、网页上其他公司的广告与推荐一律忽略。重点："
EXTRACT_ANSWER = '"same_company": true 或 false（网页主要内容是否就是这家公司）'
# the same two for a division of a legal entity
EXTRACT_DIVISION_SCOPE = """「{company}」是法人「{legal}」内部的事业部「{division}」，不是独立法人。先判断网页主要讲的是谁（relation）：
- self：这个事业部「{division}」；求人写着勤务地或所属是这个事业部的也算；
- legal：法人「{legal}」整体，或同一法人内部的其他事业部（「〇〇社」这样的社内公司、事业部、分店）；
- other：别的法人（控股公司、子公司、关联公司、名字相似的公司）。
self 和 legal 都要提取网页上明确写出的事实；不是讲「{division}」的事实，每条开头写明说的是谁，如「【法人整体】」「【〇〇社】」。other 以及网页上其他公司的广告与推荐一律忽略。重点："""
EXTRACT_DIVISION_ANSWER = '"relation": "self / legal / other 之一"'
EXTRACT_PROMPT = """你在帮求职者调查日本公司「{company}」。{hint}下面是一个网页的正文摘录（{kind}）。
{scope}
初任给（按学历分档时每一档各写一条：大学卒・学部卒 / 修士了・大学院卒 / 博士了 等，金额照原文，不要只写大学卒那一档）、
基本给 / 固定残業代、赏与（次数、月数）、昇给、各种手当、
住宅手当 / 家赁补助 / 社宅 / 寮 / 借上社宅（金额、自付额、条件、年限）、转勤与勤务地、
工作时间、加班时长、年间休日、有休取得、离职率、平均勤续、平均年龄、员工数、营收与利润、事业内容与主要客户、
新卒採用者数・離職者数・定着率（有几个年度就逐年写，每个年度一条，写明年份）、
是否劳动者派遣 / SES / 客先常驻 / 受托开发、派遣许可番号、口碑评分与代表性好评差评、外籍员工、研修、产休育休、退职金、
评价与等级制度、晋升速度（几年升主任/管理职、管理职年龄与比例）、员工对晋升机会的评价。
每条事实一行，保留原文数字与关键日文用语，写明年份或年度；口碑内容行首写「口碑：」。
只输出 JSON：{{{answer}, "page_type": "official / recruit / midcareer / review / news / database / other 之一", "facts": ["…"]}}"""


# one entry of the allowance list (report["allowance_items"]); the summary and the follow-up both write it
ALLOWANCE_ITEM = ('{"name": "手当名称（保留日文原文，如 資格手当、家族手当、通勤手当）", '
                  '"amount": 每月金额（日元数字；按年或一次性支付、按实际支付时写 null）, '
                  '"fixed": true（新卒全员每月固定支付）/ false（有条件或按实际）, '
                  '"condition": "金额、支付条件、上限，带 [n]"}')

# topics whose answer is metrics (value + source), with the metrics each looks for
METRIC_TOPICS = {
    "wlb": ("overtime_hours", "annual_holidays", "paid_leave_rate", "paid_leave_days"),
    "stability": ("turnover_3y", "turnover_rate", "avg_tenure_years", "employees"),
    "culture": ("review_rating",),
}
HIRES_SHAPE = '[{"year": 年度（数字）, "hired": 新卒採用者数, "left": 離職者数}]'

# Second pass for the required items the summary left empty: (what to look for, JSON shape of the answer).
# {degree} is the offer's education level.
FOLLOWUP_TOPICS = {
    "salary": (
        "月薪：新卒初任给，优先 {degree} 那一档；月薪总额 = 基本给 + 固定手当 + 固定残業代。只写网页明写的金额，"
        "年俸制时除以 12 并注明。金额是区间或「一例」时数字填下限、text 写完整区间；没有按学历分档时这个金额"
        "就是 {degree} 那一档，照填，不要因为是区间、示例或没分学历就写 null。",
        '"salary": {"monthly_total": 月薪总额（日元数字或 null）, "base_salary": 基本给（数字或 null）, '
        '"allowances": 全员一律每月固定支付的手当合计（「諸手当（一律）／月」等；不含固定残業代、通勤费；数字或 null）, '
        '"fixed_overtime_pay": 固定残業代（数字或 null）, "fixed_overtime_hours": 对应小时数（数字或 null）, '
        '"text": "按学历列出初任给与构成，标明 {degree} 那一档，带 [n]"}, '
        '"reference_pay": {"monthly": 只在完全找不到新卒初任给时填：未经验可应募的中途招聘写明的月给下限，没有的话用口碑里写明的'
        '入社初期月给（日元数字或 null，只照抄网页写的金额，不要用年收换算）, "kind": "midcareer / review", '
        '"text": "哪个岗位、哪个年度的数字，带 [n]"}',
    ),
    "allowances": (
        "手当：列出网页上出现的每一种手当（资格、家族、通勤、住宅、地域、职务、在宅勤务等），每种写金额与支付条件；"
        "不要只写「各种手当あり」。固定残業代不算手当。",
        '"allowances": {"items": [' + ALLOWANCE_ITEM + '], '
        '"allowances_total": 新卒全员每月固定支付的手当合计（不含固定残業代、通勤费、住宅手当；数字或 null）, '
        '"text": "各种手当一句话汇总，带 [n]"}',
    ),
    "bonus": (
        "赏与：每年几次、每年合计几个月分（以基本给计）。bonus_months 只能是官网、新卒招聘页原文写明的实际月数"
        "（「年2回 計○ヶ月分」「昨年度実績 ○ヶ月」）→ method 写 stated；中途招聘、口碑里的月数只能写进 text 作参考，"
        "bonus_months 写 null、method 写 review；不要用年收和月薪推算月数；都没有 → bonus_months 写 null，method 写 none。",
        '"bonus": {"bonus_times": 每年次数（数字或 null）, "bonus_months": 每年合计月数（数字或 null）, '
        '"method": "stated / review / estimated / none", "text": "赏与一句话说明，带 [n]，如「年 2 回（6 月、12 月），昨年度实绩合计 4.2 个月分 [3]」"}',
    ),
    "housing": (
        "住房支援：社宅/寮/借上社宅的有无、自付额、入住条件与年限；住宅手当/家赁补助的金额、条件与年限；转勤与勤务地。"
        "明确写了「なし」也算找到，照写并带 [n]。",
        '"housing": {' + ", ".join(
            [f'"{k}": "{label}：{hint}，带 [n]；没有依据写 null"' for k, label, hint in HOUSING_FIELDS]
            + [f'"{k}": "{hint}"' for k, hint in HOUSING_NUMBERS.items()]) + '}',
    ),
    **{topic: (
        head + "：" + "、".join(METRIC_HINTS[k] for k in keys) + "。每项写 value 和 source（来源编号 [n]），数字照抄来源原文，不要换算；"
        "官网有的以官网为准；查不到的 value 写 null。" + more,
        f'"{topic}": {{' + ", ".join(f'"{k}": {{"value": 数字或 null, "source": "[n]"}}' for k in keys) + tail + "}",
    ) for topic, head, keys, more, tail in (
        ("wlb", "工时与休假", METRIC_TOPICS["wlb"], "「20時間以内」这样的上限不是实际值，有实际平均值时用实际平均值。", ""),
        ("stability", "人员稳定性", METRIC_TOPICS["stability"],
         "按年度写明的「新卒採用者数・離職者数」逐年照抄到 new_grad_hires（两个数都有的年度才写，「-」不算 0）。",
         ', "new_grad_hires": ' + HIRES_SHAPE + ', "new_grad_hires_source": "[n]"'),
        ("culture", "口碑评分", METRIC_TOPICS["culture"], "", ""),
    )},
}
FOLLOWUP_PROMPT = """你在帮求职者补查日本公司「{company}」的必填项目，上一轮汇总没有查到。下面是从网页摘录的相关事实，[n] 是来源编号；还附有已经查到的数据。
要补查的项目：
{tasks}
规则：只用资料里有依据的数字和说法，每段文字都要带 [n]；绝对不要用行业平均或常识填补；资料讲的是别的公司（同名、同集团）时不要用；{division_rule}查不到的写 null。
只输出 JSON：{{{shape}}}
{output_rule}"""
FOLLOWUP_DIVISION_RULE = ("这家公司是法人「{legal}」内部的事业部「{division}」，标了「同一法人」的来源讲的是法人整体或其他事业部：事业部自己没有数据时可以用，"
                          "但文字里必须写明是谁的数据并加上「{reference}」；")
# facts worth handing to the follow-up, per topic
FOLLOWUP_FACT = {
    "salary": r"初任給|基本給|月給|月額|給与|固定残業|みなし|年俸|初任给|基本给|月薪|工资",
    "allowances": r"手当|津贴|补助|補助|支給|支给",
    "bonus": r"賞与|ボーナス|赏与|奖金|bonus|年収|年收|ヶ月|か月|个月|寸志|決算",
    "housing": r"住宅|社宅|寮|家賃|家赁|借上|住居|転勤|转勤|勤務地|勤务地",
    "wlb": r"残業|加班|所定外|時間外|有給|有休|年間休日|年间休日|休日",
    "stability": r"離職|离职|定着率|採用者数|勤続|勤续|従業員|社員数|员工数",
    "culture": r"評価|评价|评分|評点|スコア|口碑|口コミ|クチコミ",
}
BONUS_METHODS = {"stated", "review", "estimated"}


def _schema_text(lang: str = "zh") -> str:
    posting, message, mail, _ = CITE_LABELS.get(lang, CITE_LABELS["zh"])
    emp = ", ".join(
        f'"{k}": "{label}{"：" + hint if hint else ""}"' for _, fields in EMPLOYMENT_GROUPS for k, label, hint in fields
    )
    pay = ", ".join(f'"{k}": "{label}，数字或 null"' for k, label in PAY_FIELDS.items())
    basics = ", ".join(f'"{k}": "{label}"' for k, label in BASIC_FIELDS)
    dims = "\n".join(f'  - {k}（{label}）：{hint}' for k, label, _, hint in DIMENSIONS)
    scores = ", ".join(f'"{k}": {{"score": 0, "reason": ""}}' for k, *_ in DIMENSIONS)
    metrics = ", ".join(f'"{k}": {{"value": "{METRIC_HINTS[k]}，数字或 null", "source": "[n] 或 {posting}/{message}/{mail}"}}' for k in METRIC_HINTS)
    housing = ", ".join(f'"{k}": "{label}：{hint}，带 [n]"' for k, label, hint in HOUSING_FIELDS)
    housing += ", " + ", ".join(f'"{k}": "{hint}"' for k, hint in HOUSING_NUMBERS.items())
    allowance = ALLOWANCE_ITEM + "（网页上出现的每一种手当各一项，只能依据网络资料）"
    return f"""输出 JSON 结构（键名保持英文，值为字符串说明里的内容）：
{{
  "official_name": "正式公司名（日文）",
  "intro": "用一两句大白话（合计 80 字以内）告诉完全不了解这家公司的求职者它是干什么的：做什么产品或服务、卖给谁、靠什么赚钱；专业术语换成日常说法，不写数字、来源编号、评价和同名公司辨析；公司名带事业部时说这个事业部做什么；资料里看不出来写空字符串",
  "summary": "三四句话的总体结论",
  "basics": {{{basics}}},
  "employment": {{{emp}}},
  "pay": {{{pay}}},
  "housing": {{{housing}}},
  "allowance_items": [{allowance}],
  "metrics": {{{metrics}}},
  "new_grad_hires": {HIRES_SHAPE}, "new_grad_hires_source": "[n]",
  "dispatch": {{"type": "{' / '.join(DISPATCH_TYPES)} 之一", "is_dispatch": "true（新人以派遣或 SES 客先常驻为主）/ false / null", "license": "派遣事业许可番号，没有写空字符串", "evidence": "判断依据，带 [n]"}},
  "business": "主营业务、主要产品/客户",
  "financials": "营收、利润、融资情况及趋势",
  "reputation": "员工口碑倾向与主要正负评价",
  "scores": {{{scores}}},
  "positives": ["优点"],
  "risks": ["风险点 / 需要警惕的地方"],
  "questions_to_ask": ["面谈或面试时建议向公司确认的问题"],
  "verify_at": ["网络资料里仍缺失、建议去核实的信息及来源"],
  "confidence": "high / medium / low —— 你对这家公司信息掌握的可信度"
}}
评分维度与标准：
{dims}"""


def stored_api_key(db: sqlite3.Connection) -> str:
    """The key saved on the settings page ('' = none); the env var is not looked at."""
    row = db.execute("SELECT value FROM settings WHERE key = ?", (API_KEY_SETTING,)).fetchone()
    return json.loads(row["value"]).strip() if row else ""


def api_key() -> str | None:
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key:
        db = connect()
        try:
            key = stored_api_key(db)
        finally:
            db.close()
    return key or None


def list_models() -> list[str]:
    """Every model id the DeepSeek account can call (GET /models, OpenAI-compatible)."""
    key = api_key()
    if not key:
        raise ResearchError("research.no_api_key")
    req = urllib.request.Request(f"{BASE_URL}/models", headers={"Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.load(res)
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise ResearchError("research.deepseek_http_error", status=e.code, detail=detail) from e
    except (urllib.error.URLError, TimeoutError) as e:
        raise ResearchError("research.deepseek_unreachable", reason=str(getattr(e, "reason", e))) from e
    return sorted({m["id"] for m in data.get("data") or [] if isinstance(m, dict) and m.get("id")})


def model_name() -> str:
    """The model of the AI chosen on the settings page (env DEEPSEEK_MODEL only sets DeepSeek's default)."""
    db = connect()
    try:
        return current_model(db)
    finally:
        db.close()


def save_api_key(db: sqlite3.Connection, key: str) -> None:
    """Settings page: store the key in the settings table ('' removes it). The env var still wins if set."""
    if key := key.strip():
        save_settings(db, {API_KEY_SETTING: key})
    else:
        db.execute("DELETE FROM settings WHERE key = ?", (API_KEY_SETTING,))


def key_status(db: sqlite3.Connection) -> dict:
    """deepseek_key: the key in use, masked (env wins over the saved one); deepseek_api_key: the saved one, as typed."""
    key = api_key()
    return {
        "deepseek_key": f"{key[:5]}…{key[-4:]}" if key and len(key) > 12 else ("••••••••" if key else ""),
        "deepseek_key_from_env": bool(os.environ.get("DEEPSEEK_API_KEY", "").strip()),
        "deepseek_api_key": stored_api_key(db),
    }


# the postings' salary is left out here; the report's prompt adds it (_first_hand pay=True) for its texts, and code reads
# the numbers (firsthand.py)
POSTING_KEYS = ("title", "employment_status", "job_type_duties", "work_locations", "work_hours",
                "holiday", "treatment", "recruitment_headcount", "personnel_sought")
POSTING_CHARS = 8000   # per posting, after dropping empty values
MESSAGE_CHARS = 6000   # all incoming messages together, newest first
MAIL_CHARS = 6000      # all mails of the company together (the user's own replies left out), newest first


def _compact(value):
    """Drop None / empty values so the raw site JSON costs fewer tokens."""
    if isinstance(value, dict):
        out = {k: _compact(v) for k, v in value.items()}
        return {k: v for k, v in out.items() if v not in (None, "", [], {})}
    if isinstance(value, list):
        return [v for v in (_compact(v) for v in value) if v not in (None, "", [], {})]
    return value


def _postings(db: sqlite3.Connection, offer_id: int) -> list[dict]:
    rows = db.execute(
        "SELECT title, summary, data, salary_monthly FROM job_postings WHERE offer_id = ? ORDER BY salary_monthly DESC, id LIMIT 3",
        (offer_id,),
    )
    out = []
    for r in rows:
        try:
            data = json.loads(r["data"])
        except json.JSONDecodeError:
            data = {}
        out.append({"title": r["title"], "summary": r["summary"], "data": data if isinstance(data, dict) else {},
                    "salary_monthly": r["salary_monthly"]})
    return out


def _first_hand(db: sqlite3.Connection, offer_id: int, postings: list[dict], media: bool = True, pay: bool = False) -> str:
    """募集要項, the company's messages and mails, and what its analyzed videos (説明会 etc.) say, as prompt text."""
    parts = []
    for i, p in enumerate(postings, 1):
        data = _compact({k: p["data"][k] for k in (*(("salary",) if pay else ()), *POSTING_KEYS) if k in p["data"]})
        body = json.dumps(data, ensure_ascii=False)[:POSTING_CHARS] if data else p["summary"]
        parts.append(f"【募集要项 {i}】{p['title']}\n{body}")
    budget, msgs = MESSAGE_CHARS, []
    for r in db.execute(
        "SELECT category, body, sent_at FROM messages WHERE offer_id = ? AND direction = 'in' "
        "ORDER BY sent_at DESC, id DESC", (offer_id,),
    ):
        if budget <= 0:
            break
        text = f"[{r['sent_at'] or ''} {r['category'] or ''}] {r['body'][:budget]}"
        budget -= len(text)
        msgs.append(text)
    if msgs:
        parts.append("【企业消息（新→旧）】\n" + "\n---\n".join(msgs))
    from .media import media_notes  # media and outbox import this module
    from .outbox import own_text
    from .sync.base import get_login
    mine = (get_login(db, "gmail").get("email") or "").strip().lower()
    budget, mails = MAIL_CHARS, []
    for r in db.execute(
        "SELECT subject, body, sent_at, sender_addr FROM emails WHERE offer_id = ? AND excluded = 0 ORDER BY sent_at DESC, id DESC",
        (offer_id,),
    ):
        if budget <= 0:
            break
        if mine and (r["sender_addr"] or "").lower() == mine:
            continue  # the user's own replies say nothing about the company
        text = f"[{r['sent_at'] or ''}] {r['subject'] or ''}\n{own_text(r['body'])[:budget]}"
        budget -= len(text)
        mails.append(text)
    if mails:
        parts.append("【企业邮件（新→旧）】\n" + "\n---\n".join(mails))
    if media and (notes := media_notes(db, offer_id)):
        parts.append("【公司相关视频的内容（说明会等，本地语音识别后由 AI 总结，专有名词可能有误）】\n" + notes)
    return "\n\n".join(parts)


def _num(value) -> float | None:
    """270000 / '270,000円' / '27万' -> number; anything else -> None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.replace(",", "").replace("，", "")
        if m := re.search(r"(\d+(?:\.\d+)?)\s*万", text):  # the amount the 万 belongs to, not a year before it
            return float(m.group(1)) * 10_000
        for m in re.finditer(r"\d+(?:\.\d+)?", text):
            if not re.match(r"\s*年", text[m.end():]):  # 2024年度 is a year, not the number
                return float(m.group())
    return None


def apply_salary(report: dict, degree: str) -> dict:
    """Replace the model's salary score with one computed against the new-graduate starting-pay statistic.
    The pay numbers are the ones apply_sources settled on.

    Compared amount = (base + fixed allowances) × 12 + base × bonus months, against the statistic × (12 + typical
    bonus months). Fixed overtime pay is left out, as the statistic (所定内給与) excludes it. Housing support is not added
    (it mostly holds only for some: distance, single, rent), nor is a bonus assumed: with the bonus unknown only the
    monthly pay is compared.
    """
    raw = report.get("pay") if isinstance(report.get("pay"), dict) else {}
    pay = {k: _num(raw.get(k)) for k in PAY_FIELDS}
    if pay["base_salary"] is None and pay["monthly_total"] is not None:
        pay["base_salary"] = pay["monthly_total"] - (pay["fixed_overtime_pay"] or 0) - (pay["allowances"] or 0)
    if pay["monthly_total"] is None and pay["base_salary"] is not None:
        pay["monthly_total"] = pay["base_salary"] + (pay["fixed_overtime_pay"] or 0) + (pay["allowances"] or 0)
    housing_info = report.get("housing") or {}
    pay["housing_allowance"] = housing_info.get("allowance_amount")
    pay["company_housing_rent"] = housing_info.get("company_housing_rent")
    report["pay"] = pay
    if pay["base_salary"] is None and pay["monthly_total"] is None:
        report["pay_source_code"], report["pay_source_params"] = "research.pay_source_none", {}

    if pay["bonus_months"] is not None and not 0 < pay["bonus_months"] <= 12:
        pay["bonus_months"] = None  # an amount written where the months go
    base = pay["base_salary"]
    if not base:
        report["salary_analysis"] = None
        if isinstance(report.get("scores"), dict):
            report["scores"].pop("salary", None)  # no computed salary score -> no total, not one the model guessed
        return report
    bench_label, bench = GRAD_BENCHMARKS.get(degree, GRAD_BENCHMARKS["master"])
    regular = base + (pay["allowances"] or 0)
    bonus_known = pay["bonus_months"] is not None
    bonus = pay["bonus_months"] if bonus_known else None
    package = regular * 12 + base * (bonus or 0)
    bench_package = bench * (12 + (TYPICAL_BONUS_MONTHS if bonus_known else 0))
    ratio = package / bench_package
    score = max(0, min(10, round(SALARY_BASELINE + (ratio - 1) * SALARY_SCORE_SLOPE, 1)))
    report["salary_analysis"] = {
        "benchmark_label": bench_label,  # stored label, kept in Chinese
        "benchmark_code": "research.benchmark_bachelor" if bench_label == "大学卒" else "research.benchmark_master",
        "benchmark": bench,
        "benchmark_source": GRAD_BENCHMARK_SOURCE,
        "regular": regular,
        "regular_ratio": regular / bench,
        "bonus_months_used": bonus,
        "bonus_assumed": False,  # never: an unknown bonus is left out on both sides
        "package": package,
        "benchmark_package": bench_package,
        "package_ratio": ratio,
        "estimated_annual": (pay["monthly_total"] or regular) * 12 + base * bonus if bonus_known else None,
    }
    reason_parts = [
        {"code": "research.salary_regular", "params": {
            "regular_yen": f"{regular:,.0f}", "benchmark_yen": f"{bench:,.0f}", "diff": f"{regular / bench - 1:+.0%}"}},
        {"code": "research.salary_bonus", "params": {"bonus": f"{bonus:g}"}} if bonus_known
        else {"code": "research.salary_bonus_unknown", "params": {}},
    ]
    reason_parts.append({"code": "research.salary_ratio", "params": {"ratio": f"{ratio:.0%}"}})
    report.setdefault("scores", {})
    if not isinstance(report["scores"], dict):
        report["scores"] = {}
    report["scores"]["salary"] = {"score": score, "reason": "", "reason_parts": reason_parts, "basis": "data"}
    return report


def _interp(x: float, anchors: list[tuple[float, float]]) -> float:
    if x <= anchors[0][0]:
        return anchors[0][1]
    for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return anchors[-1][1]


def _posting_metrics(postings: list[dict]) -> dict:
    """年間休日 / 月平均残業 from the postings' structured fields (OfferBox format)."""
    found = {}
    for p in postings:
        holidays = _num((p["data"].get("holiday") or {}).get("annual_holiday"))
        overtime = _num((p["data"].get("work_hours") or {}).get("monthly_average_overtime_hours"))
        if holidays and "annual_holidays" not in found:
            found["annual_holidays"] = holidays
        if overtime is not None and "overtime_hours" not in found:
            found["overtime_hours"] = overtime
    return found


def apply_metrics(report: dict, posting_metrics: dict, official: frozenset | set = frozenset()) -> dict:
    """Score wlb / stability / culture from known metrics; the model's score stays only where none is known.
    A number of the 募集要項 replaces one from elsewhere, but not one the company's own site gives (official: its [n])."""
    raw = report.get("metrics") if isinstance(report.get("metrics"), dict) else {}
    metrics = {k: _num(raw.get(k)) for k in METRICS}
    sources = report.setdefault("metric_sources", {})
    for key, value in posting_metrics.items():
        if metrics[key] is None or not official & {int(n) for n in CITE.findall(sources.get(key) or "")}:
            if metrics[key] != value:
                sources[key] = "（募集要项）"
            metrics[key] = value
    report["metrics"] = metrics
    if not isinstance(report.get("scores"), dict):
        report["scores"] = {}

    by_dim: dict[str, list[tuple[dict, float]]] = {}
    for key, (_label, _unit, dim, anchors) in METRICS.items():
        value = metrics[key]
        if value is None or any(metrics[k] is not None for k in METRIC_PREFERRED.get(key, ())):
            continue
        sub = _interp(value, anchors)
        part = {"code": f"research.score_{key}", "params": {"value": f"{value:g}", "score": f"{sub:.1f}"}}
        if key == "early_turnover" and report.get("early_turnover"):
            part["params"] |= {k: report["early_turnover"][k] for k in ("hired", "left")}
        if key == "review_rating" and report.get("review_site"):
            part = {"code": "research.score_review_rating_site", "params": {**part["params"], "site": report["review_site"]}}
        by_dim.setdefault(dim, []).append((part, sub))
    for dim, parts in by_dim.items():
        report["scores"][dim] = {
            "score": round(sum(s for _, s in parts) / len(parts), 1),
            "reason": "",
            "reason_parts": [p for p, _ in parts],
            "basis": "data",
        }
    return report


class ResearchError(Exception):
    """code = a research.* code the frontend translates; params = its values."""

    def __init__(self, code: str, **params):
        super().__init__(code)
        self.code = code
        self.params = params


def _offer_context(offer: dict) -> str:
    lines = [f"公司名：{offer['company']}"]
    for key, label in [("position", "职位"), ("location", "地点"), ("work_style", "工作方式"),
                       ("source", "Offer 来源"), ("source_url", "Offer 链接"), ("tags", "标签")]:
        if offer.get(key):
            lines.append(f"{label}：{offer[key]}")
    notes = (offer.get("notes") or "").split(SALARY_MARK)[0].strip()  # without the synced 初任給 note: pay comes from the web
    if notes:
        lines.append(f"求职者备注：{notes[:800]}")
    return "\n".join(lines)


def _parse_json(text: str) -> dict:
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        out = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start >= 0 and end > start:
            out = json.loads(text[start:end + 1])
        else:
            raise
    if not isinstance(out, dict):
        raise ValueError("not a JSON object")
    return out


class Trace:
    """One research run as it happens: the stage timeline and every DeepSeek exchange (prompt, reasoning, answer).
    The page reads it while the run is going (the answer streams in); it is saved to research_runs afterwards."""

    def __init__(self):
        self.t0 = time.time()
        self.stages: list[dict] = []  # {code, start, end}: seconds from the start of the run
        self.calls: list[dict] = []
        self._lock = threading.Lock()
        self.fetch: dict = {}  # how fetching went: the official site (webresearch.gather info) and every page that failed
        self.provider: str | None = None  # the AI of the run, fixed when it starts: a switch on the settings page meanwhile does not mix them

    def now(self) -> float:
        return round(time.time() - self.t0, 2)

    def stage(self, code: str):
        with self._lock:
            if self.stages and self.stages[-1]["code"] == code:
                return
            t = self.now()
            if self.stages:
                self.stages[-1]["end"] = t
            self.stages.append({"code": code, "start": t, "end": None})

    def call(self, stage: str, label: str, model: str, messages: list[dict]) -> dict:
        with self._lock:
            call = {"id": len(self.calls) + 1, "stage": stage, "label": label, "model": model, "messages": messages,
                    "reasoning": "", "content": "", "finish_reason": None, "usage": None, "error": None,
                    "start": self.now(), "seconds": None, "provider": self.provider}
            self.calls.append(call)
        return call

    def end(self):
        with self._lock:
            if self.stages and self.stages[-1]["end"] is None:
                self.stages[-1]["end"] = self.now()

    def timing(self) -> dict:
        stages = {}
        for s in self.stages:
            if s["end"] is not None:
                stages[s["code"]] = round(stages.get(s["code"], 0) + s["end"] - s["start"], 1)
        summary = next((c for c in reversed(self.calls) if c["stage"] == "research.stage_summarize"), None)
        return {"stages": stages, "summary_chars": len(summary["reasoning"]) + len(summary["content"]) if summary else None}

    def dump(self) -> dict:
        with self._lock:
            return {"stages": [dict(s) for s in self.stages], "calls": [dict(c) for c in self.calls], "fetch": dict(self.fetch)}


def _stream(req: urllib.request.Request, call: dict):
    """Read a streamed chat completion (SSE) into call: reasoning (thinking models only), content, usage."""
    with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
        for raw in res:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue  # blank separators and ': keep-alive' comments
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                chunk = json.loads(data)
            except json.JSONDecodeError:
                continue
            if chunk.get("usage"):
                call["usage"] = chunk["usage"]
            for choice in chunk.get("choices") or []:
                delta = choice.get("delta") or {}
                if delta.get("reasoning_content"):
                    call["reasoning"] += delta["reasoning_content"]
                if delta.get("content"):
                    call["content"] += delta["content"]
                if choice.get("finish_reason"):
                    call["finish_reason"] = choice["finish_reason"]


def _chat(messages: list[dict], model: str, temperature: float = 0.3, call: dict | None = None) -> dict:
    """One chat call to the AI chosen on the settings page -> the parsed JSON object (ChatGPT / Gemini: llm.py).
    The reasoner has no JSON mode, so _parse_json picks the object out.
    The answer is streamed into call (a Trace call) so the page can show the reasoning while it is written.

    No max_tokens is sent: reasoning tokens count toward it, so any cap we picked would let a thinking model spend
    it on reasoning alone (finish_reason 'length', the answer empty or cut off). The server's own limit applies.
    The answer is not always JSON, and any model may occasionally wrap or garble it: an answer that does not
    parse is asked once more."""
    provider = (call or {}).get("provider") or active_provider()
    key = api_key() if provider == "deepseek" else None
    if provider == "deepseek" and not key:
        raise ResearchError("research.no_api_key")
    if provider == "deepseek" and any(m.get("images") for m in messages):  # its chat API reads text only
        raise ResearchError("research.vision_unsupported", provider=PROVIDERS[provider])
    call = call if call is not None else {"reasoning": "", "content": ""}
    reasked = False
    started = time.time()
    try:
        while True:
            if provider != "deepseek":
                call.update(reasoning="", content="", finish_reason=None)
                try:
                    stream_chat(provider, messages, model, temperature, call)
                except LLMError as e:
                    raise ResearchError(e.code, **e.params) from e
                try:
                    return _parse_json(call["content"])
                except ValueError as e:
                    if reasked:
                        truncated = call.get("finish_reason") == "length"
                        raise ResearchError("research.llm_truncated" if truncated else "research.llm_bad_json",
                                            provider=PROVIDERS[provider]) from e
                    reasked = True
                    continue
            body = {"model": model, "messages": messages, "stream": True, "stream_options": {"include_usage": True}}
            if model != "deepseek-reasoner":
                body["response_format"] = {"type": "json_object"}
                body["temperature"] = temperature
            req = urllib.request.Request(
                f"{BASE_URL}/chat/completions",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
            )
            call.update(reasoning="", content="", finish_reason=None)
            try:
                _stream(req, call)
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")[:300]
                raise ResearchError("research.deepseek_http_error", status=e.code, detail=detail) from e
            except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:  # IncompleteRead: the stream broke off
                raise ResearchError("research.deepseek_unreachable", reason=str(getattr(e, "reason", e))) from e
            try:
                return _parse_json(call["content"])
            except ValueError as e:
                if reasked:
                    truncated = call.get("finish_reason") == "length"
                    raise ResearchError("research.deepseek_truncated" if truncated else "research.deepseek_bad_json") from e
                reasked = True
    except ResearchError as e:
        call["error"] = {"code": e.code, "params": e.params}
        raise
    finally:
        call["seconds"] = round(time.time() - started, 1)


def _page_key(out: dict, page: dict) -> str:
    """Page kind as a key (official / recruit / ...); the model may answer with the Chinese label."""
    if page["official"]:
        return "official"
    raw = str(out.get("page_type") or "").strip().lower() if isinstance(out, dict) else ""
    key = next((k for k, label in PAGE_TYPES.items() if raw in (k, label)), "other")
    return "other" if key == "official" else key


def _is_same(raw) -> bool:
    return {"true": True, "false": False}.get(raw.strip().lower(), True) if isinstance(raw, str) else bool(raw)


def identity_hint(offer: dict) -> str:
    """What is known of the company besides its name, so that a page about another company of the same name (three other
    株式会社Ｎｅｘｔ came up for one offer) is told apart."""
    notes = [x for x in (offer.get("notes") or "").splitlines() if x.startswith(("业种：", "总部："))]
    known = [f"{label}：{offer[key]}" for key, label in (("tags", "标签"), ("location", "勤务地"), ("position", "招聘标题"))
             if offer.get(key)]
    if not notes and not known:
        return ""
    return (f"已知线索（{'；'.join([*notes, *known])[:400]}）。网页讲的如果是另一家同名公司（事业内容明显无关），就当作不是这家公司；"
            "事业内容相符、只是勤务地或分公司所在地不同的，仍然是这家公司；线索不足以判断时按是这家公司处理。\n")


def check_official(pages: list[dict], info: dict, known: bool = False) -> None:
    """A site taken for the company's own where the AI found not one page to be about the company is another company's
    (nex-s.co.jp for 株式会社Ｎｅｘｔ): its pages do not count. known: pages of it were accepted before."""
    own = [p for p in pages if p["official"]]
    if not own or known or any(p.get("same") for p in own):
        return
    for p in own:
        p.update(official=False, relation="other", page_type="other", facts=[])
    info.setdefault("rejected", []).append(info.get("official"))
    info["official"] = info["official_error"] = None


def extract_page(company: str, page: dict, model: str, trace: Trace | None = None, hint: str = "") -> dict:
    """Facts of one fetched page; a failed call just yields no facts.
    relation: whom the page is about: 'self', 'other' (its facts are dropped), or for a division 'legal' (the legal entity
    it belongs to, or another division of that)."""
    kind = "公司官网" if page["official"] else page["url"]
    if split := split_division(company):
        scope = EXTRACT_DIVISION_SCOPE.format(company=company, legal=split[0], division=split[1])
        answer = EXTRACT_DIVISION_ANSWER
    else:
        scope, answer = EXTRACT_SCOPE.format(company=company), EXTRACT_ANSWER
    messages = [
        {"role": "system", "content": EXTRACT_PROMPT.format(company=company, kind=kind, scope=scope, answer=answer, hint=hint)},
        {"role": "user", "content": f"标题：{page['title']}\nURL：{page['url']}\n\n{page['text']}"},
    ]
    call = trace.call("research.stage_extract", f"[{page['n']}] {page['title'] or page['url']}", model, messages) if trace else None
    try:
        out = _chat(messages, model, temperature=0.1, call=call)
    except ResearchError as e:
        if e.code in FATAL_CODES:
            raise
        return {"relation": "other", "page_type": "", "facts": [], "same": True}  # not read: says nothing about whose page it is
    facts = [str(f).strip() for f in out.get("facts") or [] if str(f).strip()] if isinstance(out, dict) else []
    out = out if isinstance(out, dict) else {}
    if split:
        relation = str(out.get("relation") or "").strip().lower()
        if relation not in ("self", "legal", "other"):
            relation = "legal"  # unclear: kept, but not as the division's own
        same = relation != "other"
        if page["official"] and relation == "other":
            relation = "legal"  # the site is the legal entity's
    else:
        same = _is_same(out.get("same_company", True))
        relation = "self" if page["official"] or same else "other"
    return {"relation": relation, "page_type": _page_key(out, page), "facts": facts if relation != "other" else [],
            "same": same or bool(facts)}


def _page_tag(page: dict) -> str:
    tag = "官网" if page["official"] else PAGE_TYPES.get(page["page_type"], "网页")
    if page.get("relation") == "legal":
        tag += "，同一法人"
    if page.get("ai_text"):
        tag += "，仅搜索摘要"
    return tag


def _web_text(pages: list[dict]) -> str:
    lines = ["【网络资料】（[n] 是来源编号；官网与新卒招聘数据优先，口碑仅供参考）"]
    for p in pages:
        if not p["facts"]:
            continue
        lines.append(f"[{p['n']}]（{_page_tag(p)}）{p['title']} {p['url']}")
        lines += [f"- {f}" for f in p["facts"]]
        if p["dispatch_licenses"]:
            lines.append(f"- 页面中出现派遣事业许可番号：{'、'.join(p['dispatch_licenses'])}")
    return "\n".join(lines) if len(lines) > 1 else "【网络资料】没有找到这家公司的相关网页。"


def call_deepseek(offer: dict, model: str, first_hand: str = "", web: str = "", lang: str = "zh",
                  trace: Trace | None = None, degree: str = "master") -> dict:
    words = RESULT_WORDS.get(lang, RESULT_WORDS["zh"])
    cite = dict(zip(("cite_posting", "cite_message", "cite_mail", "cite_video"), CITE_LABELS.get(lang, CITE_LABELS["zh"])))
    system = SYSTEM_PROMPT.format(not_found=words["not_found"], unknown=words["unknown"], degree=degree_label(degree),
                                  division_rule=division_rule(offer["company"], words),
                                  output_rule=OUTPUT_RULES.get(lang, OUTPUT_RULES["zh"]), **cite)
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": "\n\n".join(filter(None, [_offer_context(offer), first_hand, web, _schema_text(lang)]))},
    ]
    call = trace.call("research.stage_summarize", offer["company"], model, messages) if trace else None
    return _chat(messages, model, call=call)


def _followup_material(pages: list[dict], topics: list[str]) -> str:
    wanted = re.compile("|".join(FOLLOWUP_FACT[t] for t in topics), re.I)
    lines = []
    for p in pages:
        facts = [f for f in p["facts"] if wanted.search(f)]
        if facts:
            lines.append(f"[{p['n']}]（{_page_tag(p)}）{p['title']} {p['url']}")
            lines += [f"- {f}" for f in facts]
    return "\n".join(lines)


def _found(text, cited_ok: set[int]) -> bool:
    """A text answer that cites a fetched page and says more than 'not found'."""
    text = str(text or "").strip()
    return bool({int(n) for n in CITE.findall(text)} & cited_ok) and not NOT_FOUND_ONLY.fullmatch(text)


def _allowance_items(raw, cited_ok: set[int]) -> list[dict]:
    items = []
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict) or not str(item.get("name") or "").strip():
            continue
        condition = str(item.get("condition") or "").strip()
        if not _found(condition, cited_ok):
            continue  # every allowance must cite a page
        fixed = item.get("fixed")
        if isinstance(fixed, str):
            fixed = {"true": True, "false": False}.get(fixed.strip().lower())
        items.append({"name": str(item["name"]).strip(), "amount": _num(item.get("amount")),
                      "fixed": fixed if isinstance(fixed, bool) else None, "condition": condition})
    return items


def _checked(report: dict, pages: list[dict], first_hand: str) -> dict:
    """A copy of the report as it will stand once its numbers are checked: what the follow-up has to look for is decided on
    this, so a number that will be thrown out (a mid-career bonus, one not in its source) counts as missing."""
    out = copy.deepcopy(report)
    out["allowance_items"] = _allowance_items(out.get("allowance_items"), {p["n"] for p in pages if p["facts"]})
    return apply_hires(verify_numbers(prefer_openwork(out, pages), pages, first_hand), pages, first_hand)


def missing_required(checked: dict, cited_ok: set[int], posting_metrics: dict) -> list[str]:
    """Required items (FOLLOWUP_TOPICS) the report (_checked) has no number or text for."""
    pay = checked["pay"]
    housing = checked.get("housing") if isinstance(checked.get("housing"), dict) else {}
    metrics = {**checked["metrics"], **{k: v for k, v in posting_metrics.items() if v is not None}}

    def none(*keys) -> bool:
        return all(metrics.get(k) is None for k in keys)

    missing = []
    if _num(pay.get("monthly_total")) is None and _num(pay.get("base_salary")) is None:
        missing.append("salary")
    if not checked.get("allowance_items"):
        missing.append("allowances")
    if _num(pay.get("bonus_months")) is None:
        missing.append("bonus")
    if not any(_found(housing.get(k), cited_ok) for k in ("company_housing", "housing_allowance")):
        missing.append("housing")
    if none("overtime_hours") or none("annual_holidays") or none("paid_leave_rate", "paid_leave_days"):
        missing.append("wlb")
    if none("turnover_3y", "early_turnover", "turnover_rate") or none("avg_tenure_years"):
        missing.append("stability")
    if none("review_rating"):
        missing.append("culture")
    return missing


def still_critical(checked: dict, posting_metrics: dict, has_pay: bool) -> list[str]:
    """What is worth a second round: a dimension of the score without a single number behind it. has_pay: the 募集要項
    gives the monthly pay (what a message says only stands in, so a published one is still looked for)."""
    pay, metrics = checked["pay"], {**checked["metrics"], **posting_metrics}
    out = []
    if not has_pay and _num(pay.get("monthly_total")) is None and _num(pay.get("base_salary")) is None:
        out.append("salary")
    return out + [topic for topic in METRIC_TOPICS
                  if all(metrics.get(k) is None for k, m in METRICS.items() if m[2] == topic)]


PLAN_PROMPT = """你在帮求职者调查日本公司「{company}」，按公司名搜索后仍然没有找到下面这些数据：
{tasks}
请根据这家公司的已知线索（代表者、所在地、事业内容、商品或服务名、集团、旧公司名、简称或英文名等）写出更有针对性的日文搜索词，目标依次是：
1. 找到这家公司自己的官网和采用页（同名公司多时，用代表者名、所在地、商品名区分）；
2. 官网没有的，找写有这些数据的新卒招聘页、求人页、口碑页。
规则：每条搜索词都要带公司名（或它的简称、品牌名）；不要写求职者的任何信息；最多 8 条，不要重复已经搜过的；topic 从 {topics} 里选。
只输出 JSON：{{"queries": [{{"topic": "salary", "q": "搜索词"}}]}}"""


def plan_queries(offer: dict, topics: list[str], pages: list[dict], first_hand: str, model: str, trace: Trace) -> list[tuple[str, str]]:
    """The second round's search queries, written by the AI from what is known about the company; [] when that fails."""
    company = offer["company"]
    asked = [q.format(c=company) for t in topics for q in FOLLOWUP[t][0]]
    known = "\n".join(f"- {p['title']} {p['url']}" for p in pages if p["facts"])[:3000]
    messages = [
        {"role": "system", "content": PLAN_PROMPT.format(
            company=company, topics=" / ".join(topics), tasks="\n".join(f"- {FOLLOWUP_TOPICS[t][0][:80]}" for t in topics))},
        {"role": "user", "content": "\n\n".join(filter(None, [
            _offer_context(offer), first_hand[:6000], f"【已找到的网页】\n{known}", "【已搜过】\n" + "\n".join(asked)]))},
    ]
    try:
        out = _chat(messages, model, temperature=0.3, call=trace.call("research.stage_followup", f"{company}：搜索词", model, messages))
    except ResearchError as e:
        if e.code in FATAL_CODES:
            raise
        return []
    got = [(str(q.get("topic")), str(q.get("q") or "").strip()) for q in out.get("queries") or [] if isinstance(q, dict)]
    return [(t, q) for t, q in got if t in topics and q and q not in asked][:8]


def deepen_required(report: dict, offer: dict, pages: list[dict], model: str, degree: str, lang: str, trace: Trace, say,
                    checkable: str = "", posting_metrics: dict | None = None, has_pay: bool = False) -> dict:
    """What the report has no number for is searched for by itself, on the company's own site first. When a dimension of the
    score still has nothing after that, once more with queries the AI writes for this company."""
    posting_metrics = posting_metrics or {}

    def cited_ok():
        return {p["n"] for p in pages if p["facts"]}

    known = len(pages)
    checked = _checked(report, pages, checkable)
    if topics := missing_required(checked, cited_ok(), posting_metrics):
        report = _followup_round(report, checked, topics, None, offer, pages, model, degree, lang, trace, say)
        checked = _checked(report, pages, checkable)
    if critical := still_critical(checked, posting_metrics, has_pay):
        # everything still missing is asked of the pages this brings up, the critical items first
        topics = list(dict.fromkeys(critical + missing_required(checked, cited_ok(), posting_metrics)))
        if queries := plan_queries(offer, topics, pages, checkable, model, trace):
            report = _followup_round(report, checked, topics, queries, offer, pages, model, degree, lang, trace, say)
    if new := [p for p in pages[known:] if p["facts"]]:
        report = refresh_texts(report, new, offer, {p["n"] for p in pages if p["facts"]}, model, lang, trace)
    return report


REFRESH_PROMPT = """你在帮求职者调查日本公司「{company}」。报告写好之后又找到了下面这些网页。请把报告里因此过时的文字改过来：
- 只改两种地方：原来写「{unknown}」「未核实」「未找到」而这些网页里有答案的；与这些网页矛盾的（公司官网优先）。没有变化的字段不要输出。
- 每个数字照抄网页，句末写来源编号 [n]；网页没写的不要补，不要编造；{division_rule}
- intro 仍是一两句大白话，只说这家公司是干什么的，不写数字和来源编号；只有与这些网页矛盾、或原来为空时才改。
- summary 仍是三四句话的总体结论；positives / risks / questions_to_ask / verify_at 有变化时输出改好后的完整列表，已经有答案的问题删掉。
- 不要提「补查」「新资料」这类过程。
只输出 JSON，只含有变化的字段：{{"intro": "", "summary": "", "basics": {{}}, "employment": {{}}, "business": "", "financials": "", "reputation": "", "positives": [], "risks": [], "questions_to_ask": [], "verify_at": []}}（basics、employment 里的键名沿用原报告）
{output_rule}"""


def refresh_texts(report: dict, new: list[dict], offer: dict, cited_ok: set[int], model: str, lang: str, trace: Trace) -> dict:
    """The texts were written before the follow-up: brought up to date with the pages it found, so the summary does not call
    unknown what the cards show. A failure leaves them as they were."""
    company, split = offer["company"], split_division(offer["company"])
    words = RESULT_WORDS.get(lang, RESULT_WORDS["zh"])
    plain, lists = ("intro", "summary", "business", "financials", "reputation"), ("positives", "risks", "questions_to_ask", "verify_at")
    current = {k: report.get(k) for k in (*plain, "basics", "employment", *lists)}
    messages = [
        {"role": "system", "content": REFRESH_PROMPT.format(
            company=company, unknown=words["unknown"], output_rule=OUTPUT_RULES.get(lang, OUTPUT_RULES["zh"]),
            division_rule=FOLLOWUP_DIVISION_RULE.format(legal=split[0], division=split[1], reference=words["reference"]) if split else "")},
        {"role": "user", "content": f"【现在的报告】\n{json.dumps(current, ensure_ascii=False)}\n\n{_web_text(new)}"},
    ]
    try:
        out = _chat(messages, model, temperature=0.1, call=trace.call("research.stage_followup", f"{company}：更新文字", model, messages))
    except ResearchError as e:
        if e.code in FATAL_CODES:
            raise
        return report
    for key in plain:
        if isinstance(out.get(key), str) and out[key].strip():
            report[key] = out[key].strip()
    for key in lists:
        if isinstance(out.get(key), list) and (items := [str(x).strip() for x in out[key] if str(x).strip()]):
            report[key] = items
    checked_by = {t for texts in PAY_TEXTS.values() for t in texts}  # the pay numbers are checked by what these cite
    for group in ("basics", "employment"):
        have = report.get(group) if isinstance(report.get(group), dict) else {}
        for key, text in (out.get(group) or {}).items() if isinstance(out.get(group), dict) else ():
            if key in have and _found(text, cited_ok) and not (key in checked_by and _found(have[key], cited_ok)):
                have[key] = str(text).strip()
        report[group] = have
    return report


def _followup_round(report: dict, checked: dict, topics: list[str], queries: list[tuple[str, str]] | None, offer: dict,
                    pages: list[dict], model: str, degree: str, lang: str, trace: Trace, say) -> dict:
    """Search for the topics alone, extract the new pages and ask the AI once more with every related fact. New pages are
    appended to pages (numbered after them); an answer counts only where it cites a page with facts and the report had
    nothing that stands (checked) yet. Failures leave the report as it was."""
    company = offer["company"]
    say("research.stage_followup", 0, 1)

    def progress(code, done, total):
        say("research.stage_followup" if code == "research.stage_search" else code, done, total)

    try:
        extra = gather_followup(company, topics, {p["url"] for p in pages}, progress, provider=trace.provider, fresh=True,
                                degree=degree, queries=queries, info=trace.fetch)
    except SearchUnavailable:
        extra = []
    for n, page in enumerate(extra, len(pages) + 1):
        page["n"] = n
        page["ai_text"] = bool(page.get("from_search")) and trace.provider not in (None, *DEEPSEEK_SEARCH)
    hint = identity_hint(offer)
    with ThreadPoolExecutor(EXTRACT_WORKERS) as pool:
        for page, got in zip(extra, pool.map(lambda p: extract_page(company, p, model, trace, hint), extra)):
            page.update(got)
    check_official(extra, trace.fetch, any(p["official"] for p in pages))
    pages += extra

    material = _followup_material(pages, topics)
    if not material:
        return report
    label = degree_label(degree)
    split = split_division(company)
    pay = report.get("pay") if isinstance(report.get("pay"), dict) else {}
    employment = report.get("employment") if isinstance(report.get("employment"), dict) else {}
    system = FOLLOWUP_PROMPT.format(
        company=company,
        tasks="\n".join(f"- {FOLLOWUP_TOPICS[t][0]}" for t in topics).replace("{degree}", label),
        shape=", ".join(FOLLOWUP_TOPICS[t][1] for t in topics).replace("{degree}", label),
        division_rule=FOLLOWUP_DIVISION_RULE.format(legal=split[0], division=split[1],
                                                    reference=RESULT_WORDS.get(lang, RESULT_WORDS["zh"])["reference"]) if split else "",
        output_rule=OUTPUT_RULES.get(lang, OUTPUT_RULES["zh"]),
    )
    known = {"pay": {k: v for k, v in checked["pay"].items() if v is not None},
             "employment": {k: employment.get(k) for k in ("monthly_salary", "salary_breakdown", "bonus", "allowances")}}
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": f"已查到的数据：{json.dumps(known, ensure_ascii=False)}\n\n【网络资料】\n{material}"},
    ]
    call = trace.call("research.stage_followup", company, model, messages)
    try:
        out = _chat(messages, model, temperature=0.1, call=call)
    except ResearchError as e:
        if e.code in FATAL_CODES:
            raise
        return report
    cited_ok = {p["n"] for p in pages if p["facts"]}
    pay, employment = dict(pay), dict(employment)

    def open_pay(key) -> bool:  # empty, or a number that did not stand the check
        return _num(checked["pay"].get(key)) is None

    texts = {p["n"]: p["text"] for p in pages if p["facts"] and not p.get("ai_text")}

    def proven(value, text) -> bool:
        """The number stands in a page the text cites: not the one that failed the check once more, with other pages cited."""
        value = _num(value)
        return value is not None and any(_stands_in(value, _amounts(texts.get(int(n), ""))) for n in CITE.findall(str(text or "")))

    def part(topic) -> dict:
        got = out.get(topic) if topic in topics else None
        return got if isinstance(got, dict) else {}

    def fill_text(key, text):
        if not _found(employment.get(key), cited_ok):
            employment[key] = text

    got = part("salary")
    if _found(got.get("text"), cited_ok):
        for key in ("monthly_total", "base_salary", "allowances", "fixed_overtime_pay", "fixed_overtime_hours"):
            if open_pay(key) and proven(got.get(key), got["text"]):
                pay[key] = _num(got.get(key))
                employment["monthly_salary"] = got["text"]  # the text a number is checked by has to be its own
        fill_text("monthly_salary", got["text"])
    reference = got.get("reference_pay") if isinstance(got.get("reference_pay"), dict) else out.get("reference_pay")
    if isinstance(reference, dict) and _num(reference.get("monthly")) and _found(reference.get("text"), cited_ok):
        report["reference_pay"] = {"monthly": _num(reference["monthly"]), "text": str(reference["text"]),
                                   "kind": "review" if "review" in str(reference.get("kind")) else "midcareer"}
    got = part("allowances")
    items = _allowance_items(got.get("items"), cited_ok)
    if items:
        report["allowance_items"] = items
        if _num(pay.get("allowances")) is None:
            pay["allowances"] = _num(got.get("allowances_total"))
        if _found(got.get("text"), cited_ok):
            fill_text("allowances", got["text"])
    got = part("bonus")
    months = _num(got.get("bonus_months"))
    if got.get("method") == "stated" and months is not None and 0 < months <= 12 and proven(months, got.get("text")):
        pay["bonus_months"] = months
        pay["bonus_times"] = pay.get("bonus_times") or _num(got.get("bonus_times"))
        employment["bonus"] = got["text"]
        report["bonus_method"] = got["method"]
    got = part("housing")
    housing = dict(report.get("housing")) if isinstance(report.get("housing"), dict) else {}
    # each housing text and the amount that belongs to it
    for key, number in (("company_housing", "company_housing_rent"), ("housing_allowance", "allowance_amount"), ("relocation", None)):
        if not _found(housing.get(key), cited_ok) and _found(got.get(key), cited_ok):
            housing[key] = got[key]
            if number:
                housing[number] = got.get(number)
    report["pay"], report["employment"], report["housing"] = pay, employment, housing
    metrics, sources = report["metrics"], report["metric_sources"]
    for topic, keys in METRIC_TOPICS.items():
        got = part(topic)
        for key in keys:
            item = got.get(key)
            if checked["metrics"].get(key) is None and isinstance(item, dict) and _num(item.get("value")) is not None:
                metrics[key], sources[key] = item["value"], str(item.get("source") or "").strip()
        if topic == "stability" and got.get("new_grad_hires") and not checked.get("early_turnover"):
            report["new_grad_hires"], report["new_grad_hires_source"] = got["new_grad_hires"], got.get("new_grad_hires_source")
    return report


def apply_allowances(report: dict, cited_ok: set[int]) -> dict:
    """The allowance list keeps only items that cite a fetched page."""
    report["allowance_items"] = _allowance_items(report.get("allowance_items"), cited_ok)
    return report


CITE = re.compile(r"\[(\d+)\]")
# a housing answer that only says 'not found' / 'unknown' in any output language; it is stored as null
NOT_FOUND_ONLY = re.compile(r"(未找到|未知|不明|not found|unknown|見つからず)\W*(\[\d+\])*", re.I)


def apply_housing(report: dict, cited_ok: set[int]) -> dict:
    """Housing support counts only when it cites a fetched page; everything else is dropped."""
    raw = report.get("housing") if isinstance(report.get("housing"), dict) else {}
    housing, cited = {}, {}
    for key, *_ in HOUSING_FIELDS:
        text = str(raw.get(key) or "").strip()
        refs = {int(n) for n in CITE.findall(text)} & cited_ok
        cited[key] = bool(refs)
        housing[key] = text if refs and not NOT_FOUND_ONLY.fullmatch(text) else None  # None = nothing found (frontend shows research.housing_missing)
    housing["allowance_amount"] = _num(raw.get("allowance_amount")) if cited["housing_allowance"] else None
    housing["company_housing_rent"] = _num(raw.get("company_housing_rent")) if cited["company_housing"] else None
    report["housing"] = housing
    return report


def apply_dispatch(report: dict, pages: list[dict]) -> dict:
    raw = report.get("dispatch") if isinstance(report.get("dispatch"), dict) else {}
    kind = str(raw.get("type") or "").strip()
    kind = next((t for t in DISPATCH_TYPES if t.split("（")[0] in kind), "未知")
    is_dispatch = raw.get("is_dispatch")
    if isinstance(is_dispatch, str):
        is_dispatch = {"true": True, "false": False}.get(is_dispatch.strip().lower())
    if kind in ("SES（客先常驻）", "人才派遣"):
        is_dispatch = True
    elif kind in ("自社业务", "受托开发") and is_dispatch is None:
        is_dispatch = False
    report["dispatch"] = {
        "type": kind,
        "is_dispatch": is_dispatch if isinstance(is_dispatch, bool) else None,
        "license": str(raw.get("license") or "").strip(),
        "evidence": str(raw.get("evidence") or "").strip(),
        "licenses_found": [
            {"n": p["n"], "license": lic} for p in pages if p["facts"] for lic in p["dispatch_licenses"]
        ],
    }
    return report


# ---------- numbers checked against the sources ----------

FIRST_HAND_LABELS = re.compile(r"募集要[项項]|消息|邮件|郵件|メール|メッセージ|posting|message|mail", re.I)
# pay fields whose number must stand in a source; derived ones (base from total) are worked out after the check
PAY_CHECKED = ("monthly_total", "base_salary", "fixed_overtime_pay", "fixed_overtime_hours", "bonus_months")
PAY_TEXTS = {  # the employment texts whose citations say where a pay number comes from
    "monthly_total": ("monthly_salary", "salary_breakdown"), "base_salary": ("monthly_salary", "salary_breakdown"),
    "fixed_overtime_pay": ("salary_breakdown", "monthly_salary"), "fixed_overtime_hours": ("salary_breakdown", "monthly_salary"),
    "bonus_months": ("bonus",), "allowances": ("allowances", "salary_breakdown", "monthly_salary"),
}


# review sites by host: the review rating says which one it comes from (their scales differ)
REVIEW_SITES = {
    "openwork.jp": "OpenWork", "syukatsu-kaigi.jp": "就活会議", "onecareer.jp": "ONE CAREER",
    "en-hyouban.com": "エン カイシャの評判", "jobtalk.jp": "転職会議", "career.levtech.jp": "レバテック",
}
# OpenWork's company-wide rating: the number right before the list of rating labels (「3.31 待遇面の満足度 社員の士気
# …」), or 「総合評価 3.31」; a single reviewer's is 「回答者による総合評価 3.6 回答日 … 待遇面の満足度 4.0」, not taken
OPENWORK_RATING = [
    re.compile(r"(?<![\d.])([1-5]\.\d{1,2})\s+待遇面の満足度\s+(?![\s\d.])"),
    re.compile(r"(?<!回答者による)総合評価\s*[:：]?\s*([1-5]\.\d{1,2})(?![\d.])"),
]


def _review_site(url: str) -> str:
    host = (urllib.parse.urlsplit(url).hostname or "").removeprefix("www.")
    return next((name for h, name in REVIEW_SITES.items() if host == h or host.endswith("." + h)), host)


def prefer_openwork(report: dict, pages: list[dict]) -> dict:
    """The review rating is OpenWork's company-wide one whenever a fetched OpenWork page about this company shows it,
    whatever site the model took it from: one scale from company to company. Read from the page text, so it is checked
    like any other number; without such a page the model's rating (another site's) stays."""
    metrics, sources = report.setdefault("metrics", {}), report.setdefault("metric_sources", {})
    for page in pages:
        if not page.get("facts") or page.get("ai_text") or _review_site(page["url"]) != "OpenWork":
            continue
        if "/compa/" in page["url"]:
            continue  # a comparison page: another company's rating stands next to this one's
        for pattern in OPENWORK_RATING:
            m = pattern.search(page.get("text") or "")
            if m:
                metrics["review_rating"] = float(m.group(1))
                sources["review_rating"] = f"[{page['n']}]（OpenWork）"
                return report
    return report


def mark_review_site(report: dict, pages: list[dict]) -> dict:
    """Which site the (checked) review rating comes from, shown next to it."""
    cited = [int(n) for n in CITE.findall((report.get("metric_sources") or {}).get("review_rating") or "")]
    by_n = {p["n"]: p for p in pages}
    has_rating = (report.get("metrics") or {}).get("review_rating") is not None
    report["review_site"] = next((_review_site(by_n[n]["url"]) for n in cited if n in by_n), None) if has_rating else None
    return report


def split_metric_sources(report: dict) -> dict:
    """metrics come as {key: {value, source}}: the numbers stay in metrics, the sources go to metric_sources
    (an older answer with bare numbers has no source, so its numbers are not scored)."""
    raw = report.get("metrics") if isinstance(report.get("metrics"), dict) else {}
    metrics, sources = {}, {}
    for key in METRICS:
        item = raw.get(key)
        if isinstance(item, dict):
            metrics[key], sources[key] = item.get("value"), str(item.get("source") or "").strip()
        else:
            metrics[key], sources[key] = item, ""
    report["metrics"], report["metric_sources"] = metrics, sources
    return report


def _amounts(text: str) -> list[float]:
    """Every number in a text, also as yen where it is written with 万 / 千 (26万 -> 260000, 26万5千 / 26万5000 -> 265000,
    260千円 -> 260000). Full-width digits and thousands separators are read too."""
    text = unicodedata.normalize("NFKC", text or "").replace(",", "").replace("，", "")
    out = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(万|千)?(?:\s*(\d+(?:\.\d+)?)\s*(千)?)?", text):
        a, unit, b, unit2 = m.group(1), m.group(2), m.group(3), m.group(4)
        v = float(a)
        out.append(v)
        if unit == "万":
            yen = v * 10_000
            if b is not None:
                yen += float(b) * (1_000 if unit2 == "千" else 1) if (unit2 or len(b.split(".")[0]) == 4) else 0
                out.append(float(b))
            out += [v * 10_000, yen]
        elif unit == "千":
            out.append(v * 1_000)
            if b is not None:
                out.append(float(b))
        elif b is not None:
            out.append(float(b))
    return out


def _stands_in(value: float, amounts: list[float]) -> bool:
    """value is one of the numbers (rounding allowed: 3.72 for 3.7, 15.94 for 15.9)."""
    tol = max(abs(value) * 0.005, 0.051)
    return any(abs(a - value) <= tol for a in amounts)


BONUS_MONTHS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:ヶ|か|カ|ヵ|ケ|箇|个|個)\s*月")
BONUS_WORD = re.compile(r"賞与|ボーナス|赏与|奖金|bonus", re.I)


class _Sources:
    """The texts the numbers are checked against: each fetched page by its number (not the pages whose text is only a
    search AI's account of them, nor pages without facts) and the first-hand material (postings, messages, mails)."""

    def __init__(self, pages: list[dict], first_hand: str):
        self.pages = {p["n"]: p for p in pages if p["facts"] and not p.get("ai_text")}
        self.ai_pages = {p["n"] for p in pages if p.get("ai_text")}
        # employee-review pages (OpenWork, 就活会議 …, or judged a review page when extracted)
        self.reviews = {p["n"] for p in pages
                        if p.get("page_type") == "review" or _review_site(p.get("url") or "") in REVIEW_SITES.values()}
        # where a pay / housing number counts as the company's actual new-grad terms: its own site and new-grad
        # recruit pages (not mid-career postings, reviews, databases), and the offer's own material
        self.actual = {p["n"] for p in pages if p.get("official") or p.get("page_type") == "recruit"} | {"first_hand"}
        self.first_hand = first_hand
        self._cache: dict = {}

    def amounts(self, key) -> list[float]:
        if key not in self._cache:
            text = self.first_hand if key == "first_hand" else self.pages[key]["text"] if key in self.pages else ""
            self._cache[key] = _amounts(text)
        return self._cache[key]

    def cited(self, *texts) -> list:
        """The sources the texts cite: page numbers ([n] of pages that can be checked) and 'first_hand'."""
        keys = []
        for text in texts:
            text = str(text or "")
            keys += [int(n) for n in CITE.findall(text) if int(n) in self.pages]
            if FIRST_HAND_LABELS.search(re.sub(r"\[\d+\]", "", text)):
                keys.append("first_hand")
        return list(dict.fromkeys(keys))

    def found(self, value: float, keys: list) -> bool:
        return any(_stands_in(value, self.amounts(k)) for k in keys)

    def found_beyond_reviews(self, value: float, keys: list) -> bool:
        return self.found(value, [k for k in keys if k not in self.reviews])

    def found_actual(self, value: float, keys: list) -> bool:
        return self.found(value, [k for k in keys if k in self.actual])

    def text(self, key) -> str:
        return self.first_hand if key == "first_hand" else self.pages[key]["text"] if key in self.pages else ""

    def bonus_in_actual(self, months: float, keys: list) -> bool:
        """The months written as a bonus («賞与 年2回 計4.5ヶ月», «ボーナス実績 4か月分») in the company's own or a new-grad
        source: a bare 4 elsewhere on the page (昇給年4回) does not count."""
        return any(abs(float(m.group(1)) - months) <= 0.05 and BONUS_WORD.search(text[max(0, m.start() - 60):m.start()])
                   for k in keys if k in self.actual for text in [self.text(k)] for m in BONUS_MONTHS_RE.finditer(text))

    def cites_any(self, *texts) -> bool:
        """The texts cite a page, checkable or not (a search AI's account, a page without facts)."""
        return any(CITE.search(str(t or "")) for t in texts)


def verify_numbers(report: dict, pages: list[dict], first_hand: str) -> dict:
    """Every number that is scored or shown as a money card has to stand in the source it comes from: pay in the pages
    the salary / bonus texts cite (any checkable page when they cite none), an allowance or housing amount in the pages
    its own text cites, a metric in the source written next to it. A number that is not there is dropped (null: not
    scored) and listed in report["unverified"] with what it was, so the page can show it as unchecked.
    The model's own arithmetic (a bonus worked out from 年収, method 'estimated') is not looked for: it is marked as such."""
    src = _Sources(pages, first_hand)
    every_page = list(src.pages)
    unverified, checked = [], 0
    # allowance amounts (housing included) that only employee reviews give: shown in the text, not added to the pay
    # scored (they vary between reviewers and often hold only for some)
    review_only: list[dict] = []
    allowances_from_items = False

    def drop(field: str, code: str, value, reason: str, **params):
        unverified.append({"field": field, "code": code, "value": value, "reason": f"research.unverified_{reason}",
                           "params": params})

    pay = report.get("pay") if isinstance(report.get("pay"), dict) else {}
    employment = report.get("employment") if isinstance(report.get("employment"), dict) else {}
    for key in (*PAY_CHECKED, "allowances"):
        value = _num(pay.get(key))
        if value is None:
            continue
        checked += 1
        texts = [employment.get(t) for t in PAY_TEXTS[key]]
        if key == "bonus_months" and report.get("bonus_method") not in (None, "stated"):
            pay[key] = None  # a review's months or the model's arithmetic: not the company's actual bonus
            drop(f"pay.{key}", f"research.check_{key}", value, "not_new_grad")
            continue
        # every page only where the texts cite nothing: a cited page that cannot be checked (a search AI's account)
        # must not let the number pass on some other page that happens to hold it
        cited = src.cited(*texts)
        if key != "bonus_months" and cited == ["first_hand"]:
            pay[key] = None  # the 募集要項's or a message's: read by code, see apply_sources
            checked -= 1
            continue
        cited = [k for k in cited if k != "first_hand" or key == "bonus_months"]
        keys = cited or ([] if src.cites_any(*texts) else every_page)
        if not keys and src.cites_any(*texts):
            pay[key] = None
            drop(f"pay.{key}", f"research.check_{key}", value, "ai_text")
            continue
        if key == "allowances":
            fixed = [a["amount"] for a in report.get("allowance_items") or [] if a.get("fixed") and a.get("amount")]
            if fixed and abs(sum(fixed) - value) <= max(value * 0.01, 1):
                allowances_from_items = True
                continue  # the sum of the listed fixed allowances (each checked below)
        if not src.found(value, keys):
            pay[key] = None
            drop(f"pay.{key}", f"research.check_{key}", value, "not_found")
        elif key == "bonus_months" and not src.bonus_in_actual(value, keys):
            pay[key] = None  # mid-career postings, reviews: not the new-grad bonus
            drop(f"pay.{key}", f"research.check_{key}", value, "not_new_grad")
        elif key == "allowances" and not src.found_beyond_reviews(value, keys):
            pay[key] = None
            review_only.append({"field": "pay.allowances", "code": "research.check_allowances", "value": value, "params": {}})
    report["pay"] = pay

    for item in report.get("allowance_items") or []:
        if item.get("amount") is None:
            continue
        checked += 1
        cited = src.cited(item.get("condition"))
        if not src.found(item["amount"], cited):
            drop("allowance_items.amount", "research.check_allowance_amount", item["amount"], "not_found", name=item["name"])
            item["amount"] = None
        elif not src.found_beyond_reviews(item["amount"], cited):
            review_only.append({"field": "allowance_items.amount", "code": "research.check_allowance_amount",
                                "value": item["amount"], "params": {"name": item["name"]}})
            item["amount"] = None
    if allowances_from_items:  # the sum goes down with the items taken out
        fixed = [a["amount"] for a in report.get("allowance_items") or [] if a.get("fixed") and a.get("amount")]
        report["pay"]["allowances"] = sum(fixed) if fixed else None

    housing = report.get("housing") if isinstance(report.get("housing"), dict) else {}
    for number, text_key in (("allowance_amount", "housing_allowance"), ("company_housing_rent", "company_housing")):
        value = _num(housing.get(number))
        if value is None or value == 0:
            continue  # 0 = no rent to pay: nothing to look for
        checked += 1
        cited = src.cited(housing.get(text_key))
        if not src.found(value, cited):
            housing[number] = None
            drop(f"housing.{number}", f"research.check_{number}", value, "not_found")
        elif not src.found_actual(value, cited):
            housing[number] = None  # only mid-career postings / reviews give it; the text keeps what they say
            drop(f"housing.{number}", f"research.check_{number}", value, "not_new_grad")

    metrics, sources = report.get("metrics") or {}, report.get("metric_sources") or {}
    for key in METRICS:
        value = _num(metrics.get(key))
        if value is None:
            metrics[key] = None
            continue
        checked += 1
        keys = src.cited(sources.get(key))
        if not keys:
            ai = any(int(n) in src.ai_pages for n in CITE.findall(sources.get(key) or ""))
            drop(f"metrics.{key}", f"research.metric_{key}", value, "ai_text" if ai else "no_source")
            metrics[key] = None
        elif not src.found(value, keys):
            drop(f"metrics.{key}", f"research.metric_{key}", value, "not_found", source=sources.get(key))
            metrics[key] = None
        else:
            metrics[key] = value
    report["metrics"] = metrics
    report["unverified"] = unverified
    report["review_only"] = review_only
    report["verification"] = {"checked": checked, "unverified": len(unverified)}
    return report


def apply_hires(report: dict, pages: list[dict], first_hand: str) -> dict:
    """metrics.early_turnover from the yearly 新卒採用者数 / 離職者数, each year's numbers checked against the source."""
    src = _Sources(pages, first_hand)
    source = str(report.get("new_grad_hires_source") or "")
    keys, rows = src.cited(source), []
    for r in report.get("new_grad_hires") or [] if isinstance(report.get("new_grad_hires"), list) else []:
        if not isinstance(r, dict):
            continue
        year = re.search(r"(?:19|20)\d\d", str(r.get("year") or ""))
        row = {"year": int(year.group()) if year else None, "hired": _num(r.get("hired")), "left": _num(r.get("left"))}
        if None not in row.values() and any(all(_stands_in(v, src.amounts(k)) for v in row.values()) for k in keys):
            rows.append(row)
    report["new_grad_hires"] = rows
    got = report["early_turnover"] = early_turnover(rows)
    report["metrics"]["early_turnover"] = got["rate"] if got else None
    report["metric_sources"]["early_turnover"] = source if got else ""
    return report


def apply_sources(report: dict, pages: list[dict], postings: list[dict], own_texts: list[str], degree: str) -> dict:
    """Settles where the monthly pay and the bonus come from, best first (PAY_TIERS): the company's own site, this offer's
    募集要項, a new-grad page elsewhere, what the company writes in its title and messages, and last a mid-career posting or
    a review, which only stand in (REFERENCE_TIERS). Called after verify_numbers: report["pay"] holds checked web numbers."""
    src = _Sources(pages, "")
    official = [p["n"] for p in pages if p.get("official") and p["n"] in src.pages]
    pay, employment = report["pay"], report.get("employment") or {}

    def on_site(key) -> bool:
        value = _num(pay.get(key))
        cited = src.cited(*(employment.get(t) for t in PAY_TEXTS[key])) or official
        return value is not None and src.found(value, [k for k in cited if k in official])

    web = _num(pay.get("monthly_total")) or _num(pay.get("base_salary"))
    report["web_monthly"] = _num(pay.get("monthly_total")) or web
    tier, params, stand_in = None, {}, None
    if web and (on_site("monthly_total") or on_site("base_salary")):
        tier = "official"
    elif got := posting_pay(postings, degree):
        tier, stand_in = "posting", got["pay"]
        params = {"posting": got["posting"], **({"school_type": got["school_type"]} if got["school_type"] else {})}
    elif web:
        tier = "web"
    elif got := message_pay(own_texts):
        tier, stand_in, params = "message", {"monthly_total": got["monthly"]}, {"text": got["text"]}
    elif ref := report.get("reference_pay"):
        cited = {int(n) for n in CITE.findall(ref["text"])}
        hits = [p for p in pages if p["n"] in cited and p["facts"] and _stands_in(ref["monthly"], _amounts(p["text"]))]
        if hits and 150_000 <= ref["monthly"] <= 1_000_000:
            tier, stand_in = ref["kind"], {"monthly_total": ref["monthly"]}
            params = {"n": hits[0]["n"]}
            if all(p.get("ai_text") for p in hits):
                params["unread"] = True  # the search AI's account: the page itself could not be read
    if stand_in is not None:
        for key in ("monthly_total", "base_salary", "allowances", "fixed_overtime_pay", "fixed_overtime_hours"):
            pay[key] = stand_in.get(key)
        if report.get("reference"):  # the legal entity's numbers are not the ones used any more
            report["reference"]["fields"] = [f for f in report["reference"]["fields"] if not f.startswith("pay.") or "bonus" in f]
    report["pay_tier"] = tier
    code = {"posting": "posting" if params.get("school_type") else "posting_text",
            "midcareer": "midcareer_unread" if params.get("unread") else "midcareer"}.get(tier, tier or "none")
    report["pay_source_code"], report["pay_source_params"] = f"research.pay_source_{code}", params

    report["bonus_tier"] = None if _num(pay.get("bonus_months")) is None else "official" if on_site("bonus_months") else "web"
    if report["bonus_tier"] != "official" and (bonus := posting_bonus(postings)):
        if bonus["months"]:
            pay["bonus_months"], report["bonus_tier"], report["bonus_method"] = bonus["months"], "posting", "stated"
            if report.get("reference"):
                report["reference"]["fields"] = [f for f in report["reference"]["fields"] if f != "pay.bonus_months"]
        pay["bonus_times"] = bonus["times"] or _num(pay.get("bonus_times"))
    # the model may have written the 募集要項's numbers down without a page to cite: they are used after all
    left = [u for u in report["unverified"] if not (u["field"].startswith("pay.") and pay.get(u["field"][4:]) == u["value"])]
    report["verification"]["unverified"] -= len(report["unverified"]) - len(left)
    report["unverified"] = left
    return report


def mark_reference(report: dict, pages: list[dict], company: str, first_hand: str) -> dict:
    """For a division: the pay, housing and metric numbers that stand only in pages about the legal entity or its other
    divisions, so the page can mark them as reference. Called after verify_numbers (the numbers left all have a source).
    report["reference"] = {legal, division, fields: ["pay.base_salary", "metrics.turnover_3y", ...]}; None for other companies."""
    split = split_division(company)
    report["reference"] = None
    if not split:
        return report
    src = _Sources(pages, first_hand)
    legal = {p["n"] for p in pages if p.get("relation") == "legal"}
    employment, housing = report.get("employment") or {}, report.get("housing") or {}
    metric_sources = report.get("metric_sources") or {}
    texts = {f"pay.{key}": [employment.get(t) for t in PAY_TEXTS[key]] for key in (*PAY_CHECKED, "allowances")}
    texts |= {"housing.allowance_amount": [housing.get("housing_allowance")],
              "housing.company_housing_rent": [housing.get("company_housing")]}
    texts |= {f"metrics.{key}": [metric_sources.get(key)] for key in METRICS}
    fields = []
    for field, cited in texts.items():
        part, key = field.split(".")
        value = _num((report.get(part) or {}).get(key))
        if value is None:
            continue
        found = [k for k in src.cited(*cited) or list(src.pages) if key == "early_turnover" or src.found(value, [k])]
        if found and legal.issuperset(found):
            fields.append(field)
    report["reference"] = {"legal": split[0], "division": split[1], "fields": fields}
    return report


def mark_reference_scores(report: dict) -> dict:
    """The computed scores that use a number of mark_reference get reference: true."""
    fields = set((report.get("reference") or {}).get("fields") or [])
    metrics, scores = report.get("metrics") or {}, report.get("scores") or {}
    used = {"salary": {f"pay.{k}" for k in ("monthly_total", "base_salary", "allowances", "bonus_months")}}
    for key, (_label, _unit, dim, _anchors) in METRICS.items():
        if not any(metrics.get(k) is not None for k in METRIC_PREFERRED.get(key, ())):
            used.setdefault(dim, set()).add(f"metrics.{key}")
    for dim, keys in used.items():
        if isinstance(scores.get(dim), dict) and scores[dim].get("basis") == "data" and keys & fields:
            scores[dim]["reference"] = True
    return report


def compare_posting_salary(report: dict, db: sqlite3.Connection, offer_id: int | None) -> dict:
    """The monthly pay of this offer's own 募集要項 next to the one found on the web, shown so a large difference gets
    checked."""
    row = db.execute("SELECT MAX(salary_monthly) FROM job_postings WHERE offer_id = ?", (offer_id,)).fetchone() if offer_id else None
    posting = row[0] if row and row[0] else None
    web = report.get("web_monthly")
    report["posting_salary"] = posting
    report["posting_salary_gap"] = round(web / posting - 1, 3) if posting and web else None
    return report


def score_report(report: dict) -> dict:
    """Clamp the per-dimension scores and add the weighted 0-100 total and a grade.
    Without a salary score there is no total: the headline number would otherwise look like a full assessment."""
    raw = report.get("scores") if isinstance(report.get("scores"), dict) else {}
    scores = {}
    for key, *_ in DIMENSIONS:
        item = raw.get(key)
        if isinstance(item, (int, float)):
            item = {"score": item}
        if not isinstance(item, dict):
            continue
        try:
            value = max(0, min(10, round(float(item.get("score")), 1)))
        except (TypeError, ValueError):
            continue  # null = no basis; the dimension is left out of the total
        basis = "data" if item.get("basis") == "data" else "model"
        scores[key] = {"score": value, "reason": str(item.get("reason") or ""), "basis": basis}
        if basis == "data" and isinstance(item.get("reason_parts"), list):  # computed reasons: codes, see apply_salary
            scores[key]["reason_parts"] = item["reason_parts"]
        if item.get("reference") is True:  # the legal entity's numbers, see mark_reference_scores
            scores[key]["reference"] = True
        if key == "salary" and basis == "data" and report.get("pay_tier"):
            scores[key]["tier"] = report["pay_tier"]
    report["scores"] = scores
    weight_sum = sum(WEIGHTS[k] for k in scores)
    total = round(sum(s["score"] * WEIGHTS[k] for k, s in scores.items()) * 10 / weight_sum) if "salary" in scores else None
    report["total"] = total
    report["grade"] = None if total is None else next(g for floor, g in GRADES if total >= floor)
    # share of the total weight that is scored at all, and scored from data rather than the model's judgement
    report["coverage"] = weight_sum / sum(WEIGHTS.values())
    report["data_coverage"] = sum(WEIGHTS[k] for k, s in scores.items() if s["basis"] == "data") / sum(WEIGHTS.values())
    return report


def save_report(db: sqlite3.Connection, offer: dict, report: dict, model: str) -> dict:
    created = now_iso()
    db.execute(
        """INSERT INTO company_reports (company, offer_id, score, report, model, created_at) VALUES (?, ?, ?, ?, ?, ?)
           ON CONFLICT(company) DO UPDATE SET offer_id = excluded.offer_id, score = excluded.score,
               report = excluded.report, model = excluded.model, created_at = excluded.created_at""",
        (offer["company"], offer["id"], report["total"], json.dumps(report, ensure_ascii=False), model, created),
    )
    # the monthly pay found on the web fills in the offers' 月收 only where none is entered: what the user typed (often
    # the actual offer) is never overwritten; the report shows the difference instead
    monthly = (report.get("pay") or {}).get("monthly_total")
    if monthly and report.get("pay_tier") not in REFERENCE_TIERS:
        db.execute("UPDATE offers SET salary_min = ?, salary_max = ?, updated_at = ? WHERE company = ? AND salary_min IS NULL"
                   " AND salary_max IS NULL", (round(monthly), round(monthly), created, offer["company"]))
    db.commit()
    return {"company": offer["company"], "model": model, "created_at": created, **report}


def load_report(db: sqlite3.Connection, company: str) -> dict | None:
    row = db.execute("SELECT * FROM company_reports WHERE company = ?", (company,)).fetchone()
    if row is None:
        return None
    bench = benchmark(db)
    return {"company": row["company"], "model": row["model"], "created_at": row["created_at"], **json.loads(row["report"]),
            "relative": relative_score(row["score"], bench), "benchmark": bench}


def clear_report(db: sqlite3.Connection, company: str) -> None:
    """Drops the company's report; its run logs stay (they are the AI record, listed apart from the report)."""
    db.execute("DELETE FROM company_reports WHERE company = ?", (company,))
    db.commit()


def benchmark(db: sqlite3.Connection) -> dict | None:
    """The most wanted company typed in settings -> {company, total, grade}; total is None until it is researched."""
    company = get_settings(db)["benchmark_company"]
    if not company:
        return None
    row = db.execute("SELECT score FROM company_reports WHERE company = ?", (company,)).fetchone()
    total = row["score"] if row else None
    grade = None if total is None else next(g for floor, g in GRADES if total >= floor)
    return {"company": company, "total": total, "grade": grade}


def benchmark_offer(db: sqlite3.Connection) -> dict | None:
    """What a research of the benchmark company runs on: an offer of that company when there is one (its postings and
    messages feed the report), else just the name; id None keys that job in research_jobs."""
    company = get_settings(db)["benchmark_company"]
    if not company:
        return None
    row = db.execute("SELECT * FROM offers WHERE company = ? ORDER BY updated_at DESC LIMIT 1", (company,)).fetchone()
    return dict(row) if row else {"id": None, "company": company}


def relative_score(total: int | None, bench: dict | None) -> int | None:
    """total scaled so the benchmark company scores 100: better companies go above 100, worse ones below."""
    if total is None or not bench or not bench["total"]:
        return None
    return round(total * 100 / bench["total"])


RUNS_KEPT = 10  # research_runs rows kept per company (each holds every prompt, so they are large)
# stages in run order and their duration when there is no earlier run to learn from (seconds)
STAGE_ORDER = ["research.stage_prepare", "research.stage_search", "research.stage_crawl_site",
               "research.stage_fetch_pages", "research.stage_extract", "research.stage_summarize",
               "research.stage_followup"]
DEFAULT_TIMING = {
    "stages": {"research.stage_prepare": 1, "research.stage_search": 5, "research.stage_crawl_site": 25,
               "research.stage_fetch_pages": 20, "research.stage_extract": 60, "research.stage_summarize": 120,
               "research.stage_followup": 0},
    "summary_chars": 9000,  # reasoning + answer of the summary call
}


def expected_timing(db: sqlite3.Connection, model: str) -> dict:
    """Average stage durations of the latest successful runs (same model first), for the progress bar / ETA."""
    rows = db.execute("SELECT timing FROM research_runs WHERE ok = 1 AND model = ? ORDER BY id DESC LIMIT 8", (model,)).fetchall()
    if not rows:
        rows = db.execute("SELECT timing FROM research_runs WHERE ok = 1 ORDER BY id DESC LIMIT 8").fetchall()
    timings = [json.loads(r["timing"]) for r in rows]
    stages = {}
    for code, default in DEFAULT_TIMING["stages"].items():
        seen = [t["stages"][code] for t in timings if code in (t.get("stages") or {})]
        stages[code] = sum(seen) / len(seen) if seen else default
    chars = [t["summary_chars"] for t in timings if t.get("summary_chars")]
    return {"stages": stages, "summary_chars": sum(chars) / len(chars) if chars else DEFAULT_TIMING["summary_chars"]}


def estimate(trace: Trace, expected: dict, done: int, total: int) -> dict:
    """-> {progress 0-1, eta seconds, elapsed}. The current stage's rest comes from its own pace once it is under way,
    later stages from earlier runs' averages."""
    elapsed = trace.now()
    stages = expected["stages"]
    if not trace.stages:
        return {"progress": 0, "eta": round(sum(stages.values())), "elapsed": elapsed}
    cur = trace.stages[-1]
    code = cur["code"]
    if code == "research.stage_summarize":
        call = next((c for c in reversed(trace.calls) if c["stage"] == code), None)
        written = len(call["reasoning"]) + len(call["content"]) if call else 0
        frac = min(0.95, written / expected["summary_chars"])
    else:
        frac = min(1.0, done / total) if total else 0.0
    in_stage = elapsed - cur["start"]
    planned = stages.get(code, 0)
    if frac >= 0.15 and in_stage > 3:
        rest = in_stage * (1 - frac) / frac
    else:
        rest = max(planned - in_stage, planned * (1 - frac))
    idx = STAGE_ORDER.index(code) if code in STAGE_ORDER else len(STAGE_ORDER)
    rest += sum(stages[s] for s in STAGE_ORDER[idx + 1:])
    return {"progress": round(elapsed / (elapsed + rest), 3) if elapsed + rest else 0, "eta": round(rest), "elapsed": round(elapsed)}


def _start_run(db: sqlite3.Connection, offer: dict, model: str) -> int:
    run_id = db.execute(
        "INSERT INTO research_runs (company, offer_id, model, started_at) VALUES (?, ?, ?, ?)",
        (offer["company"], offer["id"], model, now_iso()),
    ).lastrowid
    db.execute(
        "DELETE FROM research_runs WHERE company = ? AND id NOT IN"
        " (SELECT id FROM research_runs WHERE company = ? ORDER BY id DESC LIMIT ?)"
        " AND id IS NOT (SELECT json_extract(report, '$.run_id') FROM company_reports WHERE company = ?)",  # the report's own run stays
        (offer["company"], offer["company"], RUNS_KEPT, offer["company"]),
    )
    db.commit()
    return run_id


def _finish_run(db: sqlite3.Connection, run_id: int, trace: Trace, error: dict | None):
    trace.end()
    db.execute(
        "UPDATE research_runs SET ok = ?, error = ?, seconds = ?, timing = ?, log = ?, finished_at = ? WHERE id = ?",
        (error is None, json.dumps(error, ensure_ascii=False) if error else None, trace.now(),
         json.dumps(trace.timing()), json.dumps(trace.dump(), ensure_ascii=False), now_iso(), run_id),
    )
    db.commit()


def list_runs(db: sqlite3.Connection, company: str) -> list[dict]:
    rows = db.execute(
        "SELECT id, model, ok, error, seconds, started_at, finished_at, json_array_length(log, '$.calls') AS calls"
        " FROM research_runs WHERE company = ? ORDER BY id DESC", (company,),
    )
    return [{**dict(r), "ok": bool(r["ok"]), "error": json.loads(r["error"]) if r["error"] else None} for r in rows]


def load_run(db: sqlite3.Connection, run_id: int) -> dict | None:
    row = db.execute("SELECT * FROM research_runs WHERE id = ?", (run_id,)).fetchone()
    if row is None:
        return None
    out = {k: row[k] for k in row.keys() if k not in ("log", "timing", "error")}
    return {**out, "ok": bool(row["ok"]), "error": json.loads(row["error"]) if row["error"] else None, **json.loads(row["log"])}


def research_offer(db: sqlite3.Connection, offer: dict, progress=None, lang: str = "zh", trace: Trace | None = None) -> dict:
    """Runs the research and records it (stages + every AI exchange) in research_runs, also when it fails.
    Search and chat both go to the AI chosen on the settings page."""
    provider = active_provider(db)
    if not ready(provider):
        if provider == "qwen":
            raise ResearchError("research.qwen_not_configured")
        raise ResearchError("research.no_api_key" if provider == "deepseek" else "research.llm_not_logged_in",
                            **({} if provider == "deepseek" else {"provider": PROVIDERS[provider]}))
    trace = trace or Trace()
    trace.provider = provider
    # one model for the whole run, so every stage of a report comes from the same model
    model = current_model(db)
    run_id = _start_run(db, offer, model)
    error = None
    try:
        return _research(db, offer, model, run_id, progress, lang, trace)
    except ResearchError as e:
        error = {"code": e.code, "params": e.params}
        raise
    except Exception as e:
        error = {"code": "research.failed", "params": {"detail": str(e)}}
        raise
    finally:
        _finish_run(db, run_id, trace, error)


def _research(db: sqlite3.Connection, offer: dict, model: str, run_id: int, progress, lang: str, trace: Trace) -> dict:
    def say(code, done, total):
        trace.stage(code)
        if progress:
            progress(code, done, total)

    degree = get_settings(db)["degree"]  # the applicant's: searched for, and the 初任給 tier taken
    try:
        pages = gather(offer["company"], say, provider=trace.provider, fresh=True, degree=degree, info=trace.fetch)
    except SearchUnavailable as e:
        raise ResearchError(e.code, **e.params) from e
    for page in pages:  # ChatGPT / Gemini: a search result's text is the AI's account of the page, not the page
        page["ai_text"] = bool(page.get("from_search")) and trace.provider not in (None, *DEEPSEEK_SEARCH)
    if not pages:
        # no web material at all: a report built on nothing would look like a real assessment, so don't save it
        raise ResearchError("research.no_pages")

    say("research.stage_extract", 0, len(pages))
    with ThreadPoolExecutor(EXTRACT_WORKERS) as pool:
        hint = identity_hint(offer)
        got_all = pool.map(lambda p: extract_page(offer["company"], p, model, trace, hint), pages)
        for i, (page, got) in enumerate(zip(pages, got_all), 1):
            page.update(got)
            say("research.stage_extract", i, len(pages))

    check_official(pages, trace.fetch)
    if not any(p["facts"] for p in pages):
        # every extraction failed (rate limit, the AI unreachable): a report from the model's memory must not replace a real one
        raise ResearchError("research.extract_failed")

    say("research.stage_summarize", 0, 1)
    postings = _postings(db, offer["id"])
    report = call_deepseek(offer, model, _first_hand(db, offer["id"], postings, pay=True), _web_text(pages), lang, trace, degree)
    report = split_metric_sources(report)
    checkable = _first_hand(db, offer["id"], postings, media=False)
    own_texts = [offer.get("position") or "", *(r["body"] or "" for r in db.execute(
        "SELECT body FROM messages WHERE offer_id = ? AND direction = 'in'", (offer["id"],)))]
    posting_metrics = _posting_metrics(postings)
    report = deepen_required(report, offer, pages, model, degree, lang, trace, say, checkable, posting_metrics,
                             has_pay=bool(posting_pay(postings, degree)))
    report["run_id"] = run_id
    used = {p["n"] for p in pages if p["facts"]}
    report["sources"] = [
        {"n": p["n"], "url": p["url"], "title": p["title"], "official": p["official"],
         "page_type": "research.page_type_official" if p["official"] else f"research.page_type_{p['page_type'] or 'other'}",
         "facts": len(p["facts"]), "used": p["n"] in used, "ai_text": bool(p.get("ai_text")),
         "relation": p.get("relation"), "error": p.get("error")}
        for p in pages
    ]
    trace.fetch["page_errors"] = {p["url"]: p["error"] for p in pages if p.get("error")}
    # no page of the official site could be fetched: shown with the sources, as the report misses its content
    report["official_error"] = {"site": trace.fetch["official"], **trace.fetch["official_error"]} if trace.fetch.get("official_error") else None
    report["official_site"] = next((p["url"] for p in pages if p["official"]), None)
    report = apply_housing(report, used)
    report = apply_allowances(report, used)
    report = apply_dispatch(report, pages)
    for item in (report.get("scores") or {}).values() if isinstance(report.get("scores"), dict) else ():
        if isinstance(item, dict):
            item.pop("basis", None)  # only the computed scores may claim a data basis
    report = prefer_openwork(report, pages)
    report = apply_hires(verify_numbers(report, pages, checkable), pages, checkable)
    report = mark_reference(report, pages, offer["company"], checkable)
    report = apply_sources(report, pages, postings, own_texts, degree)
    report = mark_review_site(report, pages)
    report = apply_salary(report, degree)
    report = apply_metrics(report, posting_metrics, {p["n"] for p in pages if p["official"]})
    report = mark_reference_scores(report)
    report = compare_posting_salary(report, db, offer["id"])
    return save_report(db, offer, score_report(report), model)


def meta() -> dict:
    return {
        "configured": ready(provider := active_provider()),
        "provider": provider,
        "provider_name": PROVIDERS[provider],
        "model": model_name(),
        "dimensions": [{"key": k, "code": f"research.dim_{k}", "weight": w} for k, _, w, _ in DIMENSIONS],
        "employment_groups": [
            {"code": GROUP_CODES[g], "fields": [{"key": k, "code": f"research.emp_{k}"} for k, _, _ in fields]}
            for g, fields in EMPLOYMENT_GROUPS
        ],
        "basic_fields": [{"key": k, "code": f"research.basic_{k}"} for k, _ in BASIC_FIELDS],
        "housing_fields": [{"key": k, "code": f"research.housing_{k}"} for k, _, _ in HOUSING_FIELDS],
        "metrics": [{"key": k, "code": f"research.metric_{k}", "dimension": dim} for k, (_, _, dim, _) in METRICS.items()],
        "dispatch_types": [{"value": t, "code": DISPATCH_CODES[t]} for t in DISPATCH_TYPES],
    }


PROMPT_PREVIEW = 300


def call_view(call: dict, full: bool = True) -> dict:
    """A Trace call for the live chat: the prompt only as a preview; reasoning / answer left out when not full."""
    user = next((m["content"] for m in call["messages"] if m["role"] == "user"), "")
    view = {k: call[k] for k in ("id", "stage", "label", "model", "start", "seconds", "error", "usage", "finish_reason")}
    view["done"] = call["seconds"] is not None
    view["prompt_preview"] = user[:PROMPT_PREVIEW]
    view["prompt_chars"] = sum(len(m["content"]) for m in call["messages"])
    if full:
        view["reasoning"], view["content"] = call["reasoning"], call["content"]
    return view


_researching: set[str] = set()  # companies being researched now, by a single run or the batch: never two runs of one company
_researching_lock = threading.Lock()


def claim_company(company: str) -> bool:
    with _researching_lock:
        if company in _researching:
            return False
        _researching.add(company)
        return True


def release_company(company: str) -> None:
    with _researching_lock:
        _researching.discard(company)


class ResearchJobs:
    """Single-offer research runs in the background (it takes a few minutes); the page polls the stage."""

    def __init__(self):
        self._lock = threading.Lock()
        self._jobs: dict[int, dict] = {}
        self._traces: dict[int, tuple[Trace, dict]] = {}  # running offer -> (its trace, expected timing)

    def snapshot(self, offer_id: int, known: set[int] = frozenset()) -> dict:
        """known = ids of finished calls the page already holds in full; they come back without their text."""
        with self._lock:
            job = dict(self._jobs.get(offer_id) or {"running": False, "code": "", "params": {}})
            trace, expected = self._traces.get(offer_id) or (None, None)
        if job["running"] and trace:
            job.update(estimate(trace, expected, job.get("done", 0), job.get("total", 0)))
            job["calls"] = [call_view(c, full=not (c["seconds"] is not None and c["id"] in known)) for c in list(trace.calls)]
        return job

    def is_running(self, company: str) -> bool:
        """A run of this company is under way, a single one or the batch's."""
        with _researching_lock:
            return company in _researching

    def call_messages(self, offer_id: int, call_id: int) -> list[dict] | None:
        """The full prompt of one call of the running job (the live view only carries a preview)."""
        with self._lock:
            trace, _ = self._traces.get(offer_id) or (None, None)
        call = next((c for c in trace.calls if c["id"] == call_id), None) if trace else None
        return call["messages"] if call else None

    def _set(self, offer_id: int, **kw):
        with self._lock:
            self._jobs[offer_id].update(kw)

    def start(self, offer: dict, lang: str = "zh") -> bool:
        with self._lock:
            # one run per company: offers of the same company share a report (the batch counts too)
            if not claim_company(offer["company"]):
                return False
            self._jobs[offer["id"]] = {"running": True, "company": offer["company"], "code": "research.stage_prepare",
                                       "params": {}, "done": 0, "total": 0,
                                       "error": None, "started_at": now_iso(), "finished_at": None}
        threading.Thread(target=self._run, args=(offer, lang), daemon=True).start()
        return True

    def _run(self, offer: dict, lang: str):
        db = connect()
        trace = Trace()
        trace.stage("research.stage_prepare")
        with self._lock:
            self._traces[offer["id"]] = (trace, expected_timing(db, model_name()))
        try:
            research_offer(db, offer,
                           lambda code, done, total: self._set(offer["id"], code=code, done=done, total=total), lang, trace)
        except ResearchError as e:
            self._set(offer["id"], error={"code": e.code, "params": e.params})
        except Exception as e:  # keep the job state consistent on unexpected failures
            self._set(offer["id"], error={"code": "research.failed", "params": {"detail": str(e)}})
        finally:
            db.close()
            with self._lock:
                self._traces.pop(offer["id"], None)
            self._set(offer["id"], running=False, finished_at=now_iso())
            release_company(offer["company"])


research_jobs = ResearchJobs()


class BatchResearch:
    """Background research queue: offers are researched one at a time, in the order they were queued."""

    def __init__(self):
        self._lock = threading.Lock()
        self._queue: list[tuple[dict, str]] = []  # (offer, lang) waiting their turn
        self._state = self._fresh(running=False)

    @staticmethod
    def _fresh(running: bool = True) -> dict:
        return {"running": running, "total": 0, "done": 0, "current": "", "current_id": None, "code": "", "params": {},
                "errors": [], "finished_at": None}

    def snapshot(self) -> dict:
        with self._lock:
            return {**self._state, "errors": list(self._state["errors"]), "queued": [o["id"] for o, _ in self._queue]}

    def _update(self, **kw):
        with self._lock:
            self._state.update(kw)

    def enqueue(self, offers: list[dict], lang: str = "zh") -> int:
        """Appends offers to the queue (one per company), starting the worker when idle; returns how many were added."""
        with self._lock:
            idle = not self._state["running"]
            if idle:
                self._state, self._queue = self._fresh(), []
            busy = {o["company"] for o, _ in self._queue} | {self._state["current"]}
            added = 0
            for offer in offers:
                if offer["company"] not in busy:
                    busy.add(offer["company"])
                    self._queue.append((offer, lang))
                    added += 1
            self._state["total"] += added
            if idle and not added:
                self._state["running"] = False
        if idle and added:
            threading.Thread(target=self._run, daemon=True).start()
        return added

    def start(self, refresh: bool = False, lang: str = "zh") -> bool:
        """Queues every active offer's company that has no report yet (all of them with refresh)."""
        if self.snapshot()["running"]:
            return False
        db = connect()
        try:
            marks = ",".join("?" * len(ACTIVE_STATUSES))
            rows = db.execute(f"SELECT * FROM offers WHERE status IN ({marks}) ORDER BY updated_at DESC", ACTIVE_STATUSES)
            done_companies = set() if refresh else {r[0] for r in db.execute("SELECT company FROM company_reports")}
            targets = [dict(r) for r in rows if r["company"] not in done_companies]
        finally:
            db.close()
        self.enqueue(targets, lang)
        return True

    def cancel(self):
        """Drops the waiting offers; the one being researched finishes."""
        with self._lock:
            self._queue.clear()
            self._state["total"] = self._state["done"] + (1 if self._state["current"] else 0)

    def _run(self):
        db = connect()
        try:
            while True:
                with self._lock:
                    if not self._queue:
                        # decided under the lock, so an enqueue either lands in this run or starts a new one
                        self._state.update(running=False, current="", current_id=None, code="", params={},
                                           finished_at=now_iso())
                        return
                    offer, lang = self._queue.pop(0)
                    self._state.update(current=offer["company"], current_id=offer["id"], code="", params={})
                if not claim_company(offer["company"]):  # researched from its own page right now: that run makes the report
                    with self._lock:
                        self._state["done"] += 1
                    continue
                try:
                    research_offer(db, offer,
                                   lambda code, done, total: self._update(code=code, params={"done": done, "total": total}),
                                   lang)
                except ResearchError as e:
                    with self._lock:
                        self._state["errors"].append({"company": offer["company"], "code": e.code, "params": e.params})
                    if e.code in FATAL_CODES:
                        self.cancel()
                except Exception as e:  # one failed company must not stop the queue
                    with self._lock:
                        self._state["errors"].append({"company": offer["company"], "code": "research.failed",
                                                      "params": {"detail": str(e)}})
                finally:
                    release_company(offer["company"])
                with self._lock:
                    self._state["done"] += 1
        finally:
            db.close()
            with self._lock:
                if self._state["running"]:  # only left running when the loop itself blew up
                    self._queue.clear()
                    self._state.update(running=False, current="", current_id=None, code="", params={},
                                       finished_at=now_iso())


batch_research = BatchResearch()
