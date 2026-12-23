"""Web search and page fetching for company background checks.

Searches with the AI chosen on the settings page, using a fixed set of Japanese queries: the DeepSeek Search API,
or the web search of ChatGPT / Gemini (llm.web_search). A result may carry the page's text (DeepSeek: the whole
page; ChatGPT / Gemini: what the answer cited from it), so a page that only renders with JavaScript, or refuses a
plain fetch, still has some text; the pages are fetched as well and the longer text is kept. Returns the plain text of
the pages that are about the company.
"""
import hashlib
import http.client
import json
import re
import socket
import ssl
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

from .database import DATA_DIR

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
TIMEOUT = 20
MAX_BYTES = 3_000_000
MAX_PAGES = 30
SEARCH_CACHE = DATA_DIR / "search_cache"
SEARCH_CACHE_TTL = 24 * 3600
PAGE_CHARS = 16_000  # text per page handed to the extractor

# (topic, query); {c} is the company name
QUERIES = [
    ("官网", "{c} 公式サイト 会社概要"),
    ("官网", "{c} 採用サイト 新卒"),
    ("待遇", "{c} 新卒 初任給 賞与"),
    ("待遇", "{c} 採用データ 募集要項"),
    ("住房", "{c} 住宅手当 社宅 寮"),
    ("住房", "{c} 家賃補助 借上社宅 福利厚生"),
    ("工作", "{c} 平均残業時間 有給休暇取得率 年間休日"),
    ("人员", "{c} 離職率 平均勤続年数 平均年齢"),
    ("晋升", "{c} 昇進 昇格 評価制度 キャリアパス"),
    ("口碑", "{c} 口コミ 評判 年収"),
    ("口碑", "{c} OpenWork 社員クチコミ 総合評価"),
    ("公司", "{c} 会社概要 売上高 従業員数"),
    ("派遣", "{c} 労働者派遣事業 許可番号"),
    ("派遣", "{c} SES 客先常駐 派遣"),
]
# the applicant's degree (settings.degree): one more 初任給 query for it, as the general ones bring up the 大卒
# amount; bachelor needs none
DEGREE_QUERIES = {
    "master": ("待遇", "{c} 初任給 修士了 大学院卒 月給"),
    "doctor": ("待遇", "{c} 初任給 博士了 博士課程修了 月給"),
}
# words of the degree's 初任給 row, kept when a long page is cut down to the parts around the keywords
DEGREE_WORDS = {
    "bachelor": ["大卒", "大学卒", "学部卒"],
    "master": ["院卒", "大学院", "修士"],
    "doctor": ["博士", "院卒", "大学院"],
}


def degree_queries(degree: str | None) -> list[tuple[str, str]]:
    return QUERIES + ([DEGREE_QUERIES[degree]] if degree in DEGREE_QUERIES else [])


def focus_keys(degree: str | None) -> list[str]:
    return FOCUS_KEYS + DEGREE_WORDS.get(degree or "", [])


# topics a division (split_division) rarely has pages of its own for: searched under the legal entity's name as well
LEGAL_TOPICS = {"待遇", "住房", "工作", "人员", "晋升", "口碑"}


def company_queries(company: str, degree: str | None) -> list[tuple[str, str]]:
    """(topic, query) of the general search. The legal entity's queries carry their own topic names, so _choose keeps
    places for their pages next to the division's."""
    queries = degree_queries(degree)
    out = [(topic, q.format(c=company)) for topic, q in queries]
    if split := split_division(company):
        out += [(topic + "（法人）", q.format(c=split[0])) for topic, q in queries if topic in LEGAL_TOPICS]
    return out


# searched on the official site once it is known ({site} = its domain): recruit pages there often render with
# JavaScript only, and the search results carry their text
OFFICIAL_QUERIES = [
    "site:{site} 新卒 募集要項 初任給",
    "site:{site} 福利厚生 手当 社宅",
    "site:{site} 会社概要 従業員数 売上",
]

# sites that carry the details we want; earlier = preferred when there are more pages than MAX_PAGES
PREFERRED_SITES = [
    "job.mynavi.jp", "job.rikunabi.com", "shokuba.mhlw.go.jp", "onecareer.jp", "openwork.jp",
    "syukatsu-kaigi.jp", "jobtalk.jp", "career-tasu.jp", "en-hyouban.com", "unistyle.jp", "offerbox.jp",
    "paiza.jp", "careermap.jp", "doda.jp", "en-japan.com", "type.jp", "green-japan.com", "wantedly.com", "kaisha-hyouban.com",
]
# job aggregators and search noise: their pages list many companies, not this one
BLOCKED = re.compile(
    r"stanby\.com|indeed\.com|duckduckgo|yahoo\.co\.jp|lycorp|bing\.com|google\.|youtube\.com|"
    r"twitter\.com|x\.com|facebook\.com|instagram\.com|baitoru|townwork|kyujinbox|\.pdf($|\?)|"
    r"/session/|/log(?:in|out)(?:[/?]|$)"  # rikunabi's /session/destroy/ came back as a result
)
# hosts that are never a company's own site (recruit media, review sites, news, databases)
NOT_OFFICIAL = re.compile(
    r"wikipedia|nikkei|prtimes|linkedin|baseconnect|houjin|salesnow|musubu|alarmbox|tsr-net|tdb\.co|"
    r"mynavi|rikunabi|r-agent|doda|en-japan|en-hyouban|openwork|jobtalk|onecareer|syukatsu|career-tasu|"
    r"unistyle|offerbox|techoffer|wantedly|green-japan|type\.jp|bizreach|\.go\.jp|xn--|minkabu|kabutan|"
    r"yahoo|irbank|buffett-code|ullet|note\.com|qiita|zenn|hatena|ameblo|navitime|mapion|itp\.ne|"
    r"openmoney|careermap|paiza|levtech|workport|jobcan|jobhakase|infomart|infoseek|jiji\.com|weblio|"
    r"excite|livedoor|biglobe|newscast|news\.|career-tetsujin|katsu-navi|mid-tenshoku|careerjobs|gaishishukatsu|"
    r"goodfind|careerconnection|en-gage|indeed|stanby|kyujinbox|hellowork|jobq|shukatsu|kaisha-hyouban"
)
MAX_OFFICIAL_PAGES = 24  # the company's own site is the first source of every number
# a job portal's page about one company: /job/39878/, /company/39876/, /company_info/10881.html,
# /corporations/8916/, /job_offers/40720; such a portal can live on any domain (長野県就活ナビ on shinmai.co.jp),
# so these never count as the company's own site
PORTAL_PAGE = re.compile(
    r"/(?:company|companies|corp|corporations?|kigyo|job|jobs|job_offers?|offers?|details?)(?:_?info)?/\d{3,}", re.I)
# official-site links worth following, matched against url + anchor text
OFFICIAL_LINK = re.compile(
    r"会社概要|企業情報|会社情報|会社案内|事業|サービス|製品|沿革|採用|リクルート|新卒|募集要項|福利厚生|制度|"
    r"働き方|働く環境|数字|データ|社員|キャリア|研修|IR|決算|業績|about|company|corporate|outline|profile|"
    r"business|service|recruit|career|benefit|welfare|number|data|ir/|financ",
    re.I,
)
OFFICIAL_SKIP = re.compile(
    r"contact|inquiry|privacy|policy|policies|harassment|/iso\d|sitemap|news|topics|press|faq|login|entry|form|cookie|"
    r"お問い合わせ|問合せ|ニュース|お知らせ|プライバシー|個人情報|サイトマップ|エントリー",
    re.I,
)
# crawl order on the official site, matched against url + anchor text: pay / welfare first, then the numbers,
# the company outline, the other recruit pages (staff interviews ...), business, IR, the rest
OFFICIAL_PRIORITY = [
    r"募集要項|requirement|初任給|給与|待遇|福利厚生|benefit|welfare|手当|社宅|寮",
    r"数字|number|data|データ|実績|results",
    r"会社概要|企業概要|outline|profile|企業情報|会社情報|about|company|corporate",
    r"新卒|newgrad|freshers|採用|recruit",
    r"事業|business|service|サービス|製品|product",
    r"IR|決算|業績|financ",
]
OWN_PRIORITY = 4  # a division's own pages go first up to this rank (its service and IR pages do not)
RECRUIT_PAGE = re.compile(r"recruit|saiyo|採用|新卒|newgrad|freshers|career", re.I)
# product catalogue pages, whatever words their paths share with the ones above (/solution/needs/data/)
PRODUCT_PAGE = re.compile(r"solution|product|製品|ソリューション|/(?:cases?|projects?|works|services?|seminars?)/", re.I)
# a site's recruit top page links to every recruit page: crawled first, with the top page
RECRUIT_HUB = re.compile(r"^/(?:[a-z]{2}/)?(?:recruit|saiyo|careers?|newgrads?|shinsotsu)/?(?:index\.html?)?$", re.I)
# the same on a host of its own: recruit.example.co.jp/
RECRUIT_HOST = re.compile(r"^(?:recruit(?:ing|ment)?|saiyo|careers?|newgrads?|shinsotsu|jobs?)\.", re.I)
# hosted recruit sites a company's own site links to, whatever the link says
RECRUIT_SERVICE = re.compile(
    r"^(?:job\.mynavi\.jp|job\.rikunabi\.com|(?:www\.)?onecareer\.jp|(?:[\w-]+\.)*hrmos\.co|herp\.careers|en-gage\.net|"
    r"(?:www\.)?wantedly\.com|open\.talentio\.com|job\.axol\.jp|[\w-]+\.saiyo\.jp|job\.career-tasu\.jp|"
    r"(?:www\.)?green-japan\.com|[\w-]+\.snar\.jp|recruit\.jobcan\.jp|[\w-]+\.jbplt\.jp)$", re.I)
# or what the link says, on any other host
RECRUIT_ANCHOR = re.compile(r"新卒|募集要項|マイナビ|リクナビ|初任給|採用|リクルート|recruit", re.I)
# title of a recruit site the company runs under another domain (watanabe-elec.rdy.jp: 「募集要項 - 採用情報サイト｜渡辺電機工業株式会社」)
OWN_RECRUIT_TITLE = re.compile(r"採用(?:情報)?(?:特設)?サイト|リクルート(?:特設)?サイト|recruit(?:ing|ment)?\s*(?:web\s*)?site|新卒採用(?:特設)?サイト", re.I)
MAX_OWN_RECRUIT_PAGES = 10
MAX_LINKED_PAGES = 8
SKIP_FILES = re.compile(r"\.(pdf|jpe?g|png|gif|zip|xlsx?|docx?)$|/en/|/english/", re.I)


def _official_priority(url: str, anchor: str = "") -> tuple[int, int]:
    """Sort key of a page to crawl: (topic rank, 0 for a recruit page else 1); the recruit top page comes first."""
    parts = urllib.parse.urlsplit(url)
    if RECRUIT_HUB.match(parts.path or "/") or (parts.path in ("", "/") and RECRUIT_HOST.match(parts.netloc)):
        return (-1, 0)
    text = url + " " + anchor
    rank = next((i for i, pat in enumerate(OFFICIAL_PRIORITY) if re.search(pat, text, re.I)), len(OFFICIAL_PRIORITY))
    recruit = RECRUIT_PAGE.search(text) is not None
    if PRODUCT_PAGE.search(url) and not recruit:
        rank = max(rank, OFFICIAL_PRIORITY.index(r"事業|business|service|サービス|製品|product"))
    return (rank, 0 if recruit else 1)


DISPATCH_LICENSE = re.compile(r"派\s?\d{2}\s?[-－‐]\s?\d{6}")


LEGAL_FORMS = r"株式会社|（株）|\(株\)|有限会社|合同会社|Co\.,?\s*Ltd\.?|Inc\.?"


def core_name(company: str) -> str:
    """'横河レンタ・リース株式会社' -> '横河レンタリース' (for matching page text); full-width 'Ｗ２' -> 'W2'."""
    return re.sub(r"[\s・･\u3000.,、]", "", re.sub(LEGAL_FORMS, "", unicodedata.normalize("NFKC", company)))


def name_variants(company: str) -> list[str]:
    """Names a page may use for the company: the whole name and, for 'Parent Division' style names,
    each part. '株式会社テクノプロ テクノプロ・デザイン社' -> [テクノプロテクノプロデザイン社, テクノプロデザイン社, テクノプロ]"""
    parts = [core_name(x) for x in re.split(r"[\s\u3000]+", re.sub(LEGAL_FORMS, " ", company)) if x.strip()]
    # a short whole name still counts ('W2株式会社' -> 'W2'); short parts of a longer name are too loose
    core = core_name(company)
    return sorted({v for v in [core, *parts] if len(v) >= 3 or (v == core and len(v) >= 2)}, key=len, reverse=True)


# words after the company name that belong to it, not to a division of it ('株式会社〇〇 ジャパン')
NOT_DIVISION = re.compile(r"^(?:ジャパン|日本|ホールディングス|グループ|グループ本社|本社)$")


def split_division(company: str) -> tuple[str, str] | None:
    """(legal entity, division) of a name that has a division (社内カンパニー, 事業部) after the legal entity:
    '株式会社テクノプロ　コンサルティング・パートナーズ' -> ('株式会社テクノプロ', 'コンサルティング・パートナーズ').
    A division publishes little of its own (初任給, 離職率, reviews): those are looked up for the legal entity too.
    None for every other name: 'ローランド ディー.ジー.株式会社' (the legal form is in the last part),
    '株式会社Works Human Intelligence' (a Latin name with spaces)."""
    parts = [p for p in re.split(r"[\s\u3000]+", company.strip()) if p]
    if len(parts) > 1 and not core_name(parts[0]):
        parts[:2] = [parts[0] + parts[1]]  # '株式会社 〇〇 △△事業部'
    if len(parts) < 2:
        return None
    legal, division = parts[0], " ".join(parts[1:])
    if (not re.search(LEGAL_FORMS, legal) or re.search(LEGAL_FORMS, division) or len(core_name(legal)) < 2
            or len(core_name(division)) < 3 or core_name(division).isascii() or NOT_DIVISION.match(core_name(division))):
        return None
    return legal, division


def mentions(company: str, *texts: str) -> bool:
    squashed = "".join(_squash(t) for t in texts)
    return any(_name_in(v, squashed) for v in name_variants(company))


def _name_in(name: str, text: str) -> bool:
    """A short latin name ('W2') must stand alone, so it doesn't match inside 'AW23'."""
    if len(name) >= 3 or not name.isascii():
        return name in text
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", text, re.I) is not None


def _squash(text: str) -> str:
    return re.sub(r"[\s・･　]", "", unicodedata.normalize("NFKC", text))


# an unreachable / misbehaving page is skipped; http.client.HTTPException covers e.g. "got more than 100 headers"
FETCH_ERRORS = (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError, ValueError)


def _get(url: str, data: bytes | None = None) -> tuple[str, str]:
    """-> (final url, decoded body)."""
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Accept-Language": "ja,en;q=0.7"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
        raw = res.read(MAX_BYTES)
        charset = res.headers.get_content_charset()
        final = re.sub(r"^(https://[^/:]+):443(?=/|$)", r"\1", res.geturl())
    if not charset:
        m = re.search(rb'charset=["\']?([\w-]+)', raw[:4000])
        charset = m.group(1).decode() if m else "utf-8"
    try:
        return final, raw.decode(charset, "replace")
    except LookupError:
        return final, raw.decode("utf-8", "replace")


RETRY_PAUSE = 1.5  # seconds before a page that was throttled or cut off is asked for again


def _get_again(url: str) -> tuple[str, str]:
    """_get, tried once more when the server was busy or dropped the connection. Not after a timeout (20 s are gone
    already), a plain refusal (403, 404 ...), an unknown host (example.co.jp where only www. exists) or a bad certificate."""
    try:
        return _get(url)
    except urllib.error.HTTPError as e:
        if e.code not in (408, 429) and e.code < 500:
            raise
    except urllib.error.URLError as e:
        if isinstance(e.reason, (TimeoutError, socket.gaierror, ssl.SSLCertVerificationError)):
            raise
    except TimeoutError:
        raise
    except (http.client.HTTPException, OSError):
        pass
    time.sleep(RETRY_PAUSE)
    return _get(url)


# Sites that do not answer the app at all (doda since 2026-12-17: every page, robots.txt too, runs into the timeout).
# After SITE_TIMEOUTS timeouts in a row a site is left alone for a while: its pages keep the search result's text, the run
# does not wait 20 s for each of them, and _choose gives the places to sites that can be read. {site: (count, time)}
SITE_TIMEOUTS = 2
SITE_PAUSE = 6 * 3600
_site_timeouts: dict[str, tuple[int, float]] = {}


def site_down(url: str) -> bool:
    count, at = _site_timeouts.get(_site(_host(url)), (0, 0.0))
    return count >= SITE_TIMEOUTS and time.time() - at < SITE_PAUSE


def _get_page(url: str) -> tuple[str, str]:
    """_get_again, not asking a site that stopped answering."""
    if site_down(url):
        raise TimeoutError("site not answering")
    site = _site(_host(url))
    try:
        out = _get_again(url)
    except FETCH_ERRORS as e:
        if fetch_error(e)["code"] == "research.fetch_timeout":
            count, at = _site_timeouts.get(site, (0, 0.0))
            _site_timeouts[site] = (count + 1 if time.time() - at < SITE_PAUSE else 1, time.time())
        raise
    _site_timeouts.pop(site, None)
    return out


def fetch_error(e: Exception) -> dict:
    """Why a page could not be fetched, as a code the frontend translates."""
    if isinstance(e, urllib.error.HTTPError):
        return {"code": "research.fetch_http", "params": {"status": e.code}}
    if isinstance(e, TimeoutError) or isinstance(getattr(e, "reason", None), TimeoutError):
        return {"code": "research.fetch_timeout", "params": {}}
    return {"code": "research.fetch_failed", "params": {"reason": str(getattr(e, "reason", None) or e)[:120]}}


SEARCH_COUNT = 10  # results per query
SEARCH_WORKERS = 6  # queries in flight at once (the API allows 100 per second)
SEARCH_RETRIES = 3  # attempts for a request that is throttled (429) or fails on the server side
LLM_SEARCH_WORKERS = 4  # ChatGPT / Gemini: each query is a model call on the plan's quota, fewer at once


class SearchUnavailable(Exception):
    def __init__(self, code: str, **params):
        super().__init__(code)
        self.code, self.params = code, params


def _search(query: str, provider: str) -> list[tuple[str, str, str]] | None:
    """One query -> [(url, title, page text)], None when it could not be answered.
    A rejected key / login or an exhausted balance stops the run: the chat calls after it would fail the same way.
    Qwen (run locally, no search of its own) searches with the DeepSeek Search API too, with the key of its own form."""
    from .llm import DEEPSEEK_SEARCH, qwen_search_key

    if provider not in DEEPSEEK_SEARCH:
        return _llm_search(query, provider)
    from .research import BASE_URL, api_key  # research imports this module

    key = api_key() if provider == "deepseek" else qwen_search_key()
    if not key:
        raise SearchUnavailable("research.no_api_key" if provider == "deepseek" else "research.qwen_no_search")
    body = json.dumps({"query": query[:128], "count": SEARCH_COUNT, "need_content": True}).encode()
    for attempt in range(SEARCH_RETRIES):
        if attempt:
            time.sleep(2 ** attempt)
        req = urllib.request.Request(f"{BASE_URL}/v1/tools/search", data=body,
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
                data = json.load(res)
        except urllib.error.HTTPError as e:
            if e.code in (401, 402, 403):
                detail = e.read().decode(errors="replace")[:300]
                raise SearchUnavailable("research.deepseek_http_error", status=e.code, detail=detail) from e
            if e.code in (408, 429) or e.code >= 500:
                continue
            return None
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError, ValueError):
            continue
        return [(r["url"], str(r.get("title") or "").strip(), str(r.get("content") or r.get("summary") or ""))
                for r in data.get("results") or [] if isinstance(r, dict) and r.get("url")]
    return None


def _llm_search(query: str, provider: str) -> list[tuple[str, str, str]] | None:
    """ChatGPT / Gemini web search; a login that is missing or expired, or a refused request, stops the run."""
    from .llm import LLMError, web_search

    for attempt in range(SEARCH_RETRIES):
        if attempt:
            time.sleep(2 ** attempt)
        try:
            results = web_search(provider, query)
        except (ValueError, http.client.HTTPException) as e:  # a non-JSON answer, a body cut off: like a network error

            continue
        except LLMError as e:
            status = e.params.get("status")
            if e.code == "research.llm_unreachable" or status in (408, 429) or (isinstance(status, int) and status >= 500):
                continue
            raise SearchUnavailable(e.code, **e.params) from e
        with ThreadPoolExecutor(8) as pool:
            return list(pool.map(_with_page, results))
    return None


def _with_page(result: tuple[str, str, str]) -> tuple[str, str, str]:
    """A result without a title (Gemini only names the site; ChatGPT pages it opened but did not cite): the page's own
    title and text, which find_official and the result filter need, as a DeepSeek result has them."""
    url, title, text = result
    if title:
        return result
    try:
        final, body = _get(url)
    except FETCH_ERRORS:
        return result
    page_title, page = page_text(body)
    return final.split("#")[0], page_title, page if len(page) > len(text) else text


def _cached(query: str, provider: str, fresh: bool = False) -> list[tuple[str, str, str]] | None:
    """fresh: search again even when a cached answer is there (a research run: researching again must not show the same
    pages as the last run); the answer is cached all the same."""
    source = {"deepseek": "DeepSeek", "qwen": "DeepSeek", "chatgpt": "ChatGPT", "gemini": "Gemini"}[provider]
    path = SEARCH_CACHE / (hashlib.sha1(f"{source}|{query}".encode()).hexdigest() + ".json")
    try:
        if not fresh and time.time() - path.stat().st_mtime < SEARCH_CACHE_TTL:
            return [tuple(r) for r in json.loads(path.read_text(encoding="utf-8"))]
    except (OSError, ValueError):
        pass
    results = _search(query, provider)
    if results:
        SEARCH_CACHE.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")
    return results


def search_all(queries: list[str], progress=None, done: int = 0, total: int | None = None,
               provider: str | None = None, fresh: bool = False) -> list[list[tuple[str, str, str]]]:
    """Run the queries, a few at a time. -> results per query: [(url, title, page text)].
    done / total place these queries in a longer search stage for the progress bar."""
    from .llm import DEEPSEEK_SEARCH, PROVIDERS, active_provider

    say = progress or (lambda *_: None)
    total = total or len(queries)
    provider = provider or active_provider()  # one provider for the whole batch (a research run passes its own)
    out = []
    with ThreadPoolExecutor(SEARCH_WORKERS if provider in DEEPSEEK_SEARCH else LLM_SEARCH_WORKERS) as pool:
        for i, results in enumerate(pool.map(lambda q: _cached(q, provider, fresh), queries), 1):
            out.append(results)
            say("research.stage_search", done + i, total)
    if queries and all(r is None for r in out):
        if provider in DEEPSEEK_SEARCH:
            raise SearchUnavailable("research.search_unavailable")
        raise SearchUnavailable("research.llm_search_unavailable", provider=PROVIDERS[provider])
    return [r or [] for r in out]


def _texts(batches: list[list[tuple[str, str, str]]]) -> dict[str, tuple[str, str]]:
    """url -> (title, text) of the search results, the longest text where a url comes back more than once."""
    out: dict[str, tuple[str, str]] = {}
    for results in batches:
        for url, title, text in results:
            url = _canon(url)
            if len(text) > len(out.get(url, ("", ""))[1]):
                out[url] = (title, text)
    return out


def _longer(fetched: tuple[str, str], hit: tuple[str, str] | None) -> tuple[str, str, bool]:
    """(title, text, from_search) of a fetched page, or the search result's text where that is longer
    (the page renders with JavaScript only, or refused the fetch). from_search: the text is the search result's, which
    with ChatGPT / Gemini is what the AI wrote about the page, not the page itself (research leaves its numbers unscored)."""
    if hit and len(hit[1]) > len(fetched[1]):
        return fetched[0] or hit[0], hit[1], True
    return fetched[0], fetched[1], False


# at most this many pages of one site: a portal with a page per job opening (doda: 50 of 160 ChatGPT results for one
# company, all mid-career) would otherwise fill every place and push out the few new-grad pages
MAX_PER_SITE = 6
MAX_DOWN_SITE = 3  # of a site that cannot be read (site_down): only the search AI's few lines about each page
# query parameters that only say where a link was clicked: the same page under them is one page
TRACKING_PARAM = re.compile(
    r"^(?:utm_\w*|func|recommendid|arearoute|site_preference|fr|from|ref|referr?er|src|trk|gclid|fbclid|yclid|_ga)$", re.I)


def _canon(url: str) -> str:
    """The url without its fragment and tracking parameters (doda's ?recommendID=ranking_oc__..., ?utm_...)."""
    url = url.split("#")[0]
    parts = urllib.parse.urlsplit(url)
    if not parts.query:
        return url
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True) if not TRACKING_PARAM.match(k)]
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def _choose(found: dict[str, dict], limit: int) -> list[dict]:
    """Search results to fetch: by hits and site, every topic keeping a few pages (housing in particular),
    no site more than MAX_PER_SITE unless there is nothing else to fill the places with."""
    ranked = sorted(found.values(), key=lambda i: (-i["hits"], _site_rank(i["url"]), i["best"]))
    chosen, per_topic, per_site = [], {}, {}

    def room(item) -> bool:
        top = MAX_DOWN_SITE if site_down(item["url"]) else MAX_PER_SITE
        return per_site.get(_site(_host(item["url"])), 0) < top

    def take(item):
        chosen.append(item)
        site = _site(_host(item["url"]))
        per_site[site] = per_site.get(site, 0) + 1
        for t in item["topics"]:
            per_topic[t] = per_topic.get(t, 0) + 1

    for item in ranked:
        if room(item) and any(per_topic.get(t, 0) < 3 for t in item["topics"]):
            take(item)
    for item in ranked:
        if item not in chosen and room(item):
            take(item)
    chosen += [i for i in ranked if i not in chosen and not site_down(i["url"])]
    return chosen[:limit]


def _site_rank(url: str) -> int:
    host = urllib.parse.urlparse(url).netloc
    return next((i for i, s in enumerate(PREFERRED_SITES) if host.endswith(s)), len(PREFERRED_SITES))


def _expand(url: str) -> list[str]:
    """A Mynavi company page also has an outline and an employment page with the numbers."""
    m = re.match(r"https://job\.mynavi\.jp/(\d\d)/pc/search/corp(\d+)/", url)
    if m:
        base = f"https://job.mynavi.jp/{m.group(1)}/pc/search/corp{m.group(2)}/"
        return [base + "outline.html", base + "employment.html"]
    return []


class _Text(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "template", "iframe"}
    BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "dt", "dd", "th", "td", "section", "table"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip, self.title, self._in_title = [], 0, "", False
        self.links, self._href, self._anchor = [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href, self._anchor = dict(attrs).get("href"), []
        if tag in self.SKIP:
            self.skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            self.links.append((self._href, "".join(self._anchor).strip()))
            self._href = None
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        elif tag == "title":
            self._in_title = False
        elif tag in ("td", "th", "dt"):
            self.parts.append(" ")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif not self.skip:
            self.parts.append(data)
            if self._href:
                self._anchor.append(data)


def _parse(body: str) -> _Text:
    parser = _Text()
    try:
        parser.feed(body)
    except Exception:  # malformed markup: keep whatever was parsed
        pass
    return parser


def page_text(body: str, parser: _Text | None = None) -> tuple[str, str]:
    parser = parser or _parse(body)
    text = re.sub(r"[ \t　]+", " ", "".join(parser.parts))
    text = re.sub(r"\s*\n\s*", "\n", text).strip()
    return parser.title.strip(), text


def _host(url: str) -> str:
    # without the port: recruit.jmas.co.jp redirects to recruit.jmas.co.jp:443, which is not another site
    return re.sub(r":\d*$", "", urllib.parse.urlparse(url).netloc.lower()).removeprefix("www.")


def _site(host: str) -> str:
    """Registered domain: recruit.example.co.jp -> example.co.jp."""
    labels = host.split(".")
    keep = 3 if re.search(r"\.(co|or|ne|ac|go|ed|lg)\.jp$", host) else 2
    return ".".join(labels[-keep:])


# a portal's page about one company under its name: /companies/mitsuiwa/, /companies/%e3%83%9f.../
PORTAL_SLUG = re.compile(r"/companies/[^/?#]+", re.I)


def find_official(company: str, results: list[tuple[int, str, str]]) -> str | None:
    """The company's own host: the one with the most different pages that carry the company name in the result title,
    then the most results, then the best rank. Pages, not results: a portal's one page about the company comes back
    for query after query (キャリアの鉄人 /companies/mitsuiwa/ 7 times against 3 pages of the real site).
    results: [(rank, url, title)]"""
    votes: dict[str, list[tuple[int, str]]] = {}
    for rank, url, title in results:
        host = _host(url)
        if (not host or NOT_OFFICIAL.search(host) or BLOCKED.search(url) or PORTAL_PAGE.search(url)
                or PORTAL_SLUG.search(url) or not mentions(company, title)):
            continue
        votes.setdefault(_site(host), []).append((rank, url.split("#")[0].rstrip("/")))
    if not votes:
        return None
    return min(votes, key=lambda h: (-len({u for _, u in votes[h]}), -len(votes[h]), min(r for r, _ in votes[h])))


def division_path(division: str, site: str, found: list[tuple[str, str]]) -> str | None:
    """Where on the legal entity's site a division has its own pages ('technopro.com/cp/', 'cp.example.co.jp/'): the
    place with the most pages whose title names the division, at least two (a news item names it too).
    found: [(url, title)] of the search results."""
    name, pages = core_name(division), {}
    for url, title in found:
        if _site(_host(url)) != site or name not in _squash(title) or SKIP_FILES.search(url.split("#")[0]):
            continue
        host, parts = _host(url), [p for p in urllib.parse.urlsplit(url).path.split("/") if p]
        place = f"{host}/" if host != site else f"{host}/{parts[0]}/" if parts else None
        if place and not OFFICIAL_SKIP.search(place):
            pages.setdefault(place, set()).add(url.split("#")[0].rstrip("/"))
    best = max(pages, key=lambda p: len(pages[p]), default=None)
    return best if best and len(pages[best]) >= 2 else None


# a search result's text stands in for an official page that could not be fetched from this length on
# (ChatGPT's results carry 200 characters at most, a fetched page has to have more than that)
MIN_PAGE_CHARS, MIN_HIT_CHARS = 200, 40
# pages of the official site known only by such a text, on top of MAX_OFFICIAL_PAGES real ones
MAX_OFFICIAL_HITS = 6
# pages about products and business, IR, the rest (rank OWN_PRIORITY and below, not a recruit page): a few tell what the
# company does, more only take time and places (jmas.co.jp: 14 of 24 were services and case studies)
MAX_BUSINESS_PAGES = 6
MIRROR = re.compile(r"^(https?://)www\d+\.", re.I)  # www0. / www1.: the same site again (jmas.co.jp: 6 of 14 places)


def _unmirror(url: str) -> str:
    return MIRROR.sub(r"\1www.", url)


def crawl_official(site: str, seeds: list[str], hits: dict[str, tuple[str, str]], progress=None,
                   own_path: str | None = None, errors: dict[str, dict] | None = None,
                   linked: dict[str, str] | None = None) -> list[dict]:
    """Breadth-first over the official site (any subdomain of `site`) from its top page and the seed
    pages, following only company / business / recruit / welfare links. hits: search-result texts by url,
    used where they are longer than what the fetch got. own_path: the division's part of the site (division_path),
    whose outline / recruit / welfare pages go first. errors: filled with url -> fetch_error of the pages that failed.
    linked: filled with the recruit pages elsewhere the site links to (its マイナビ page, its HRMOS site): url -> anchor."""
    say = progress or (lambda *_: None)
    errors = {} if errors is None else errors
    linked = {} if linked is None else linked
    hits = {**{_unmirror(u): hit for u, hit in hits.items()}, **hits}
    seeds = [_unmirror(u) for u in seeds]

    def priority(url: str, anchor: str = "") -> tuple[int, int]:
        key = _official_priority(url, anchor)
        if own_path and (_host(url) + urllib.parse.urlsplit(url).path).startswith(own_path) and key[0] < OWN_PRIORITY:
            return (-1, key[0])
        return key

    # the top page goes first (its links lead to the recruit pages); the seeds, search hits on the site, are
    # sorted like every link found, so a product page or an old news item the search turned up does not take
    # the place of the 募集要項 or the numbers page
    keys = {u: priority(u) for u in dict.fromkeys(seeds) if not SKIP_FILES.search(u)}
    top = [f"https://www.{site}/", f"https://{site}/"]
    if own_path:
        own_top = f"https://{'www.' if own_path.startswith(site) else ''}{own_path}"
        top.append(next((u for u in keys if _host(u) + urllib.parse.urlsplit(u).path == own_path), own_top))
    queue = top + sorted((u for u in keys if u not in top), key=keys.get)
    seen, pages, texts = set(), [], set()

    def fetch(url):
        try:
            final, body = _get_page(url)
        except FETCH_ERRORS as e:
            errors[url] = fetch_error(e)
            final, body = url, ""  # unreachable: the search result's text may still stand in
        return url, final, body

    def full(from_search: bool = False) -> bool:
        n = sum(p["from_search"] == from_search for p in pages)
        return n >= (MAX_OFFICIAL_HITS if from_search else MAX_OFFICIAL_PAGES)

    def business(url: str) -> bool:
        key = keys.get(url, (0, 0))
        return url not in top and key[0] >= OWN_PRIORITY and key[1] == 1

    first, n_business = True, 0
    while queue and not full():
        # first round: only the top page and the recruit top page, so the links they carry are ranked
        # before any seed takes one of the MAX_OFFICIAL_PAGES places
        batch = [u for u in queue if u in top or keys.get(u, (0,))[0] < 0][:8] if first else queue[:8]
        first = False
        room = MAX_BUSINESS_PAGES - n_business
        extra = [u for u in batch if business(u)]
        n_business += len(extra[:max(room, 0)])
        batch = [u for u in batch if u not in extra[max(room, 0):]]
        if room <= 0:
            queue = [u for u in queue if not business(u)]
        queue = [u for u in queue if u not in batch]
        batch = [u for u in batch if u not in seen]
        seen.update(batch)
        with ThreadPoolExecutor(8) as pool:
            for url, final, body in pool.map(fetch, batch):
                if _site(_host(final)) != site:
                    continue  # redirected off-site
                parser = _parse(body)
                title, text, from_search = _longer(page_text(body, parser), hits.get(url) or hits.get(final.split("#")[0]))
                if (len(text) > (MIN_HIT_CHARS if from_search else MIN_PAGE_CHARS) and text not in texts
                        and not full(from_search)):  # the whole text: a big menu makes every page start alike
                    texts.add(text)
                    pages.append({"url": final, "title": title, "text": text, "from_search": from_search,
                                  "error": errors.get(url)})
                    say("research.stage_crawl_site", min(len(pages), MAX_OFFICIAL_PAGES), MAX_OFFICIAL_PAGES)
                for href, anchor in parser.links:
                    try:
                        link = _unmirror(urllib.parse.urljoin(final, href).split("#")[0])
                    except ValueError:  # a malformed href
                        continue
                    if (link.startswith("http") and _site(_host(link)) != site and not BLOCKED.search(link)
                            and (RECRUIT_SERVICE.match(urllib.parse.urlsplit(link).netloc) or RECRUIT_ANCHOR.search(anchor))):
                        linked.setdefault(_canon(link), anchor)
                    if (link.startswith("http") and _site(_host(link)) == site and link not in seen
                            and not SKIP_FILES.search(link)
                            and not OFFICIAL_SKIP.search(link + " " + anchor)
                            and OFFICIAL_LINK.search(link + " " + anchor)):
                        # the best anchor text decides: a seed found again as 「募集要項」 moves up
                        key = priority(link, anchor)
                        if link not in keys or key < keys[link]:
                            keys[link] = key
                        if link not in queue:
                            queue.append(link)
        queue.sort(key=lambda u: keys.get(u, (-2, 0)))
    return pages


def _focus(text: str, keys: list[str], limit: int) -> str:
    """Long pages: keep the windows around the company name and pay / welfare keywords."""
    if len(text) <= limit:
        return text
    hits = sorted({m.start() for k in keys for m in re.finditer(re.escape(k), text)})
    spans, size = [], 1200
    for h in hits:
        a, b = max(0, h - size // 2), h + size // 2
        if spans and a <= spans[-1][1]:
            spans[-1][1] = b
        else:
            spans.append([a, b])
    out = "\n…\n".join(text[a:b] for a, b in spans)
    return (out or text)[:limit]


FOCUS_KEYS = ["初任給", "賞与", "ボーナス", "住宅", "社宅", "寮", "家賃", "手当", "残業", "休日", "有給", "離職",
              "勤続", "平均年齢", "従業員", "売上", "派遣", "常駐", "SES", "口コミ", "評価", "福利厚生", "年収",
              "昇進", "昇格", "等級", "管理職", "キャリアパス"]


# マイナビ's employment.html has become a list of the 募集コース: the 初任給 / 賞与 / 休日 table is on each course's own page
MYNAVI_LIST = re.compile(r"^https://job\.mynavi\.jp/\d\d/pc/(?:search/corp\d+/employment\.html|corpinfo/display(?:Prev)?RecruitingCourseList/)")
MYNAVI_COURSE = re.compile(r"/pc/corpinfo/display(?:Prev)?Employment/index/?\?.*recruitingCourseId=")


def _mynavi_course(url: str, body: str) -> tuple[str, str]:
    """(url, body) of the first course a マイナビ course list links to; the list itself when there is none."""
    if not MYNAVI_LIST.match(url):
        return url, body
    course = next((urllib.parse.urljoin(url, h) for h, _ in _parse(body).links if h and MYNAVI_COURSE.search(h)), None)
    if not course:
        return url, body
    try:
        return _get_page(course)
    except FETCH_ERRORS:
        return url, body


def _fetch(company: str, item: dict, keys: list[str], hits: dict[str, tuple[str, str]], own: bool = False) -> dict | None:
    """One search result -> page dict, or None when it has no text or does not mention the company.
    own: a page of the company's own site, which need not name it.
    hits: search-result texts by url, used where they are longer than what the fetch got."""
    error = None
    try:
        final, body = _mynavi_course(*_get_page(item["url"]))
        fetched = page_text(body)
    except FETCH_ERRORS as e:
        final, fetched, error = item["url"], ("", ""), fetch_error(e)
    title, text, from_search = _longer(fetched, hits.get(item["url"]))
    if not text:
        return None
    if not own and not mentions(company, title, text):
        return None  # page does not mention the company
    return {
        "url": final,
        "title": title or item["title"],
        "topics": sorted(item["topics"]),
        "official": own,
        "from_search": from_search,
        "error": error,
        "text": _focus(text, [company, core_name(company), *keys], PAGE_CHARS),
        "dispatch_licenses": sorted(set(m.replace(" ", "") for m in DISPATCH_LICENSE.findall(text)))[:3],
    }


def _official_page(company: str, page: dict, keys: list[str]) -> dict:
    """A page of crawl_official as gather returns it."""
    return {
        "url": page["url"], "title": page["title"], "topics": ["官网"], "official": True,
        "from_search": page["from_search"], "error": page["error"],
        "text": _focus(page["text"], [company, core_name(company), *keys], PAGE_CHARS),
        "dispatch_licenses": sorted(set(m.replace(" ", "") for m in DISPATCH_LICENSE.findall(page["text"])))[:3],
    }


def own_recruit_pages(company: str, pages: list[dict], linked: dict[str, str], keys: list[str],
                      hits: dict[str, tuple[str, str]]) -> list[dict]:
    """The company's recruit site under another domain is its own site too: its pages among `pages` are marked official,
    and the other pages it links to are fetched (returned). It is one when two of its pages turned up, or the official site
    links to it (linked), and its titles name the company and say 採用サイト. Portals and hosted recruit services are not."""
    by_host: dict[str, list[dict]] = {}
    for p in pages:
        host = _host(p["url"])
        if not (p["official"] or NOT_OFFICIAL.search(host) or BLOCKED.search(p["url"]) or RECRUIT_SERVICE.match(host)
                or PORTAL_PAGE.search(p["url"]) or PORTAL_SLUG.search(p["url"])):
            by_host.setdefault(host, []).append(p)
    linked_hosts = {_host(u) for u in linked}
    more: dict[str, str] = {}
    for host, own in by_host.items():
        if ((len(own) < 2 and host not in linked_hosts) or not all(mentions(company, p["title"]) for p in own)
                or not any(OWN_RECRUIT_TITLE.search(p["title"]) for p in own)):
            continue
        for p in own:
            p["official"] = True
        try:
            final, body = _get_page(f"https://{urllib.parse.urlsplit(own[0]['url']).netloc}/")
        except FETCH_ERRORS:
            continue
        for href, anchor in _parse(body).links:
            try:
                link = urllib.parse.urljoin(final, href or "").split("#")[0]
            except ValueError:
                continue
            if _host(link) == host and not SKIP_FILES.search(link) and not OFFICIAL_SKIP.search(link + " " + anchor):
                more.setdefault(link, anchor)
    have = {p["url"].rstrip("/") for p in pages}
    todo = sorted((u for u in more if u.rstrip("/") not in have), key=lambda u: _official_priority(u, more[u]))
    if not todo:
        return []
    with ThreadPoolExecutor(8) as pool:
        got = pool.map(lambda u: _fetch(company, {"url": u, "title": "", "topics": {"官网"}}, keys, hits, own=True),
                       todo[:MAX_OWN_RECRUIT_PAGES])
        return [p for p in got if p and p["url"].rstrip("/") not in have]


def gather(company: str, progress=None, provider: str | None = None, fresh: bool = False,
           degree: str | None = None, info: dict | None = None) -> list[dict]:
    """Search, crawl the official site, fetch and filter. degree: the applicant's (settings.degree), searched for too.
    info: filled with how the official site went: {official: its domain, official_path: the division's part of it,
    official_error: why no page of it could be fetched, official_errors: {url: error}}
    -> [{n, url, title, topics, official, text, error, dispatch_licenses}], official-site pages first"""
    info = {} if info is None else info
    core = core_name(company)
    say = progress or (lambda *_: None)
    queries, keys = company_queries(company, degree), focus_keys(degree)

    n_queries = len(queries) + len(OFFICIAL_QUERIES)
    say("research.stage_search", 0, n_queries)
    results = search_all([q for _, q in queries], progress, total=n_queries, provider=provider, fresh=fresh)
    hits = _texts(results)
    batches = [(topic, r) for (topic, _), r in zip(queries, results)]
    found: dict[str, dict] = {}
    raw = [(rank, url, title) for _, results in batches for rank, (url, title, _) in enumerate(results)]
    official = find_official(company, raw)
    official_hits = []
    if official:
        try:
            site_results = search_all([q.format(site=official) for q in OFFICIAL_QUERIES], progress,
                                      done=len(queries), total=n_queries, provider=provider, fresh=fresh)
        except SearchUnavailable as e:
            if e.code not in ("research.search_unavailable", "research.llm_search_unavailable"):
                raise
            site_results = []  # the general queries were answered: go on without these
        for url, hit in _texts(site_results).items():
            if _site(_host(url)) == official and len(hit[1]) > len(hits.get(url, ("", ""))[1]):
                hits[url] = hit
        official_hits = [url.split("#")[0] for r in site_results for url, _, _ in r if _site(_host(url)) == official]
    for topic, results in batches:
        for rank, (url, title, _) in enumerate(results):
            url = _canon(url)
            if not url.startswith("http") or BLOCKED.search(url):
                continue
            if official and _site(_host(url)) == official:
                continue  # official pages are crawled separately below
            # skip results that are clearly about another company
            if not mentions(company, title) and _site_rank(url) == len(PREFERRED_SITES) and rank > 4:
                continue
            item = found.setdefault(url, {"url": url, "title": title, "topics": set(), "hits": 0, "best": rank})
            item["topics"].add(topic)
            item["hits"] += 1
            item["best"] = min(item["best"], rank)
            for extra in _expand(url):
                found.setdefault(extra, {"url": extra, "title": title, "topics": {"待遇"}, "hits": 2, "best": 0})

    def fetch(item):
        return _fetch(company, item, keys, hits)

    linked: dict[str, str] = {}
    pages, seen = [], set()
    if official:
        say("research.stage_crawl_site", 0, MAX_OFFICIAL_PAGES)
        # the site search's pages first: they are the recruit / welfare / outline pages
        seeds = list(dict.fromkeys([*official_hits, *(u.split("#")[0] for _, u, _ in raw if _site(_host(u)) == official)]))
        split = split_division(company)
        own_path = division_path(split[1], official, [(u, t) for _, u, t in raw]) if split else None
        errors: dict[str, dict] = {}
        crawled = crawl_official(official, seeds, hits, progress, own_path, errors, linked)
        # the site as a whole: neither top page came back, nor any other page (a site whose text needs JavaScript did)
        down = all(f"https://{www}{official}/" in errors for www in ("www.", "")) and all(p["error"] for p in crawled)
        info.update(official=official, official_path=own_path, official_errors=errors,
                    official_error=errors[f"https://www.{official}/"] if down else None)
        for page in crawled:
            seen.add(page["url"])
            pages.append(_official_page(company, page, keys))
    n_official = len(pages)

    # the recruit pages the site itself links to are certainly this company's: first in line
    for url, anchor in list(linked.items())[:MAX_LINKED_PAGES]:
        for u in [url, *_expand(url)]:
            item = found.setdefault(u, {"url": u, "title": anchor, "topics": {"待遇"}, "hits": 0, "best": 0})
            item["hits"] += 10
    chosen = _choose(found, MAX_PAGES + 8)  # some will be dropped as unreachable / unrelated
    say("research.stage_fetch_pages", 0, len(chosen))
    with ThreadPoolExecutor(8) as pool:
        for i, page in enumerate(pool.map(fetch, chosen), 1):
            say("research.stage_fetch_pages", i, len(chosen))
            # the same page under another query string (?fr=..., ?utm_...) comes back with the same text
            if page and not {page["url"], page["text"]} & seen and len(pages) < n_official + MAX_PAGES:
                seen.update((page["url"], page["text"]))
                pages.append(page)
    pages += own_recruit_pages(company, pages, linked, keys, hits)
    pages.sort(key=lambda p: not p["official"])  # the company's own pages first
    for n, page in enumerate(pages, 1):
        page["n"] = n
    return pages


# follow-up search for the required items the report is missing: topic -> (queries, focus keywords)
FOLLOWUP = {
    "salary": (["{c} 新卒 初任給 基本給 募集要項", "{c} 新卒 給与 月給 固定残業代"],
               ["初任給", "基本給", "月給", "月額", "固定残業", "みなし残業", "給与", "大卒", "院卒", "修士"]),
    "allowances": (["{c} 諸手当 一覧 福利厚生", "{c} 募集要項 手当 新卒"],
                   ["手当", "諸手当", "支給", "補助", "月額", "円"]),
    "bonus": (["{c} 賞与 ヶ月分 実績", "{c} ボーナス 年2回 支給実績 新卒", "{c} 年収 賞与 口コミ"],
              ["賞与", "ボーナス", "ヶ月", "か月", "年収", "決算", "寸志", "業績", "月給", "基本給"]),
    "housing": (["{c} 住宅手当 金額 新卒", "{c} 社宅 寮 家賃 自己負担", "{c} 家賃補助 借上社宅 口コミ"],
                ["住宅", "社宅", "寮", "家賃", "借上", "住居", "転勤", "勤務地", "自己負担"]),
    "wlb": (["{c} 月平均所定外労働時間 有給休暇 平均取得日数 前年度実績", "{c} 年間休日 残業時間 募集要項"],
            ["残業", "所定外", "有給", "有休", "取得", "年間休日", "休日"]),
    "stability": (["{c} 過去3年間の新卒採用者数 離職者数 定着率", "{c} しょくばらぼ 平均勤続年数 離職者数",
                   "{c} 新卒 3年以内離職率 平均勤続年数"],
                  ["離職", "定着率", "採用者数", "勤続", "従業員", "社員数"]),
    "culture": (["{c} OpenWork 総合評価", "{c} 就活会議 総合評価 口コミ", "{c} 転職会議 エン カイシャの評判 評点"],
                ["総合評価", "評価", "口コミ", "クチコミ", "スコア", "点"]),
}
MAX_FOLLOWUP_PAGES = 16
# the same topics on the company's own site, asked before anything else ({site} = its domain)
FOLLOWUP_OFFICIAL = {
    "salary": "site:{site} 初任給 月給 募集要項 新卒採用",
    "allowances": "site:{site} 諸手当 福利厚生",
    "bonus": "site:{site} 賞与 昇給 募集要項",
    "housing": "site:{site} 社宅 寮 住宅手当 福利厚生",
    "wlb": "site:{site} 数字で見る 残業時間 有給休暇取得率 年間休日",
    "stability": "site:{site} 離職率 定着率 平均勤続年数 従業員数",
}
MAX_FOLLOWUP_OFFICIAL = 10


def gather_followup(company: str, topics: list[str], skip: set[str], progress=None, provider: str | None = None,
                    fresh: bool = False, degree: str | None = None, queries: list[tuple[str, str]] | None = None,
                    info: dict | None = None) -> list[dict]:
    """Search only for the given FOLLOWUP topics and fetch the result pages not already in skip (urls).
    degree: the applicant's; the salary search asks for its 初任給 too.
    queries: [(topic, query)] to run in place of the fixed ones (the second round's, written by the AI for this company).
    info: what gather filled in. With the official site known, the topics are searched on it too and its pages come first;
    without one, a site these results point to is crawled (info["official"] is set to it).
    -> pages like gather(), without n; the caller numbers them after its own"""
    jobs = [(t, q.format(c=company)) for t in topics for q in FOLLOWUP[t][0]]
    split = split_division(company)
    names = [company, split[0]] if split else [company]
    jobs += [(t, FOLLOWUP[t][0][0].format(c=name)) for t in topics for name in names[1:]]
    if "salary" in topics and degree in DEGREE_QUERIES:
        jobs += [("salary", DEGREE_QUERIES[degree][1].format(c=name)) for name in names]
    if queries is not None:
        jobs = queries
    info = {} if info is None else info
    official = info.get("official")
    if official:
        jobs = [(t, FOLLOWUP_OFFICIAL[t].format(site=official)) for t in topics
                if t in FOLLOWUP_OFFICIAL and queries is None] + jobs
    results = search_all([q for _, q in jobs], progress, provider=provider, fresh=fresh)
    hits = _texts(results)
    found: dict[str, dict] = {}
    keys = [k for t in topics for k in FOLLOWUP[t][1]] + (DEGREE_WORDS.get(degree or "", []) if "salary" in topics else [])
    raw = [(rank, url, title) for results_of in results for rank, (url, title, _) in enumerate(results_of)]
    pages, linked = [], {}
    new_site = None if official else find_official(company, raw)
    if new_site and new_site not in info.get("rejected", ()):
        official = info["official"] = new_site
    if official:
        # pages of the site the first crawl did not reach; the site itself when it only turned up now
        seeds = list(dict.fromkeys(_unmirror(u.split("#")[0]) for _, u, _ in raw if _site(_host(u)) == official))
        seeds = [u for u in seeds if u not in skip and not OFFICIAL_SKIP.search(u) and not SKIP_FILES.search(u)]
        if new_site:
            pages = [_official_page(company, p, keys) for p in crawl_official(official, seeds, hits, linked=linked)]
        elif seeds:
            with ThreadPoolExecutor(8) as pool:
                got = pool.map(lambda u: _fetch(company, {"url": u, "title": "", "topics": {"官网"}}, keys, hits, own=True),
                               sorted(seeds, key=_official_priority)[:MAX_FOLLOWUP_OFFICIAL])
                pages = [p for p in got if p and p["url"] not in skip]
        skip.update(p["url"] for p in pages)
    n_official = len(pages)
    for url, anchor in list(linked.items())[:MAX_LINKED_PAGES]:
        for u in [url, *_expand(url)]:
            if u not in skip:
                found[u] = {"url": u, "title": anchor, "topics": set(topics), "hits": 10, "best": 0}
    for (topic, _), results_of in zip(jobs, results):
        for rank, (url, title, _) in enumerate(results_of):
            url = _canon(url)
            if official and _site(_host(url)) == official:
                continue
            if not url.startswith("http") or BLOCKED.search(url) or url in skip:
                continue
            if not mentions(company, title) and _site_rank(url) == len(PREFERRED_SITES) and rank > 4:
                continue
            item = found.setdefault(url, {"url": url, "title": title, "topics": set(), "hits": 0, "best": rank})
            item["topics"].add(topic)
            item["hits"] += 1
            item["best"] = min(item["best"], rank)
            for extra in _expand(url):  # a マイナビ page: the 初任給 is on its 募集要項 page
                if extra not in skip and mentions(company, title):
                    found.setdefault(extra, {"url": extra, "title": title, "topics": set(topics), "hits": 5, "best": 0})
    chosen = _choose(found, MAX_FOLLOWUP_PAGES + 4)
    with ThreadPoolExecutor(8) as pool:
        for page in pool.map(lambda item: _fetch(company, item, keys, hits), chosen):
            if page and page["url"] not in skip and len(pages) < n_official + MAX_FOLLOWUP_PAGES:
                skip.add(page["url"])
                pages.append(page)
    return pages
