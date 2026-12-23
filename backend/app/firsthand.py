"""Numbers for the company report read from the offer's own material (募集要項, messages) by code, without the AI:
what stands in when the company's website does not give them (research.apply_sources)."""
import re
import unicodedata

# settings.degree -> the 初任給 rows to take, best first: (words of the row's school_type, words to leave out)
SCHOOL_ROWS = {
    "bachelor": [(("大卒", "学部", "大学"), ("大学院",))],
    "master": [(("修士", "大学院", "院卒"), ("博士",)), (("大卒", "学部", "大学"), ("大学院",))],
    "doctor": [(("博士",), ()), (("修士", "大学院", "院卒"), ()), (("大卒", "学部", "大学"), ("大学院",))],
}
MONTHLY_RANGE = (150_000, 1_000_000)  # yen; outside it the number is not a full-time monthly pay

BONUS_WORD = re.compile(r"賞与|ボーナス")
MONTHS = re.compile(r"(\d+(?:\.\d+)?)\s*(?:ヶ|か|カ|ヵ|ケ|箇|个)\s*月(?:分)?(?:\s*[×xX]\s*(\d)\s*回)?(?!\s*(?:後|以降|以上|以内|間|経過|目|未満|前))")
TIMES = re.compile(r"年\s*(\d)\s*回")

PAY_WORD = re.compile(r"月給|初任給|基本給|固定給")
AMOUNT = re.compile(r"(\d{2}(?:\.\d+)?)\s*万|(\d{3},?\d{3})\s*円")
NOT_BASE = re.compile(r"最大|最高|平均|モデル|例|アップ|増|手取り")  # 「初任給最大35万円」 is not what everyone gets


def _norm(text) -> str:
    return unicodedata.normalize("NFKC", str(text or ""))


def _yen(value) -> float | None:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0 else None


def posting_pay(postings: list[dict], degree: str) -> dict | None:
    """The pay row of the applicant's degree (else the next lower one) in the offer's 募集要項, the best paid posting first
    -> {pay: PAY_FIELDS values, posting, school_type (None: the posting gives one amount in free text)}"""
    for p in postings:
        items = [i for i in ((p["data"].get("salary") or {}).get("items") or []) if isinstance(i, dict)]
        for words, without in SCHOOL_ROWS.get(degree, SCHOOL_ROWS["master"]):
            row = next((i for i in items if any(w in (i.get("school_type") or "") for w in words)
                        and not any(w in (i.get("school_type") or "") for w in without)
                        and (_yen(i.get("total_salary")) or _yen(i.get("base_salary")))), None)
            if not row:
                continue
            per = 12 if "年" in (row.get("salary_type") or "") else 1

            def monthly(key):
                v = _yen(row.get(key))
                return round(v / per) if v else None

            pay = {"monthly_total": monthly("total_salary"), "base_salary": monthly("base_salary"),
                   "allowances": monthly("fixed_allowance"), "fixed_overtime_pay": monthly("fixed_overtime_pay"),
                   "fixed_overtime_hours": _yen(row.get("fixed_overtime_hours"))}
            if MONTHLY_RANGE[0] <= (pay["monthly_total"] or pay["base_salary"]) <= MONTHLY_RANGE[1]:
                return {"pay": pay, "posting": p["title"], "school_type": row["school_type"]}
        if p.get("salary_monthly"):  # TechOffer: an amount found in the posting's text
            return {"pay": {"monthly_total": float(p["salary_monthly"])}, "posting": p["title"], "school_type": None}
    return None


def bonus_months(text: str) -> float | None:
    """The year's bonus months in a 賞与 text; None where it is not clear which number is the year's total.
    「5.56ヵ月（夏季：2.14ヵ月、冬季：2.12ヵ月、年度末：1.3ヵ月）」 -> 5.56, 「2.75カ月分×2回」 -> 5.5"""
    found = []
    for m in MONTHS.finditer(text):
        found.append(float(m.group(1)) * int(m.group(2) or 1))
    if not found:
        return None
    top = max(found)
    rest = sum(found) - top
    # one number, the same one again, or a total followed by its parts
    if all(v == top for v in found) or abs(rest - top) <= 0.05 * top:
        return round(top, 2) if 0 < top <= 12 else None
    return None


def posting_bonus(postings: list[dict]) -> dict | None:
    """-> {months, times, posting} out of the 募集要項's 賞与 fields, months or times may be None."""
    best = None
    for p in postings:
        salary = p["data"].get("salary") or {}
        if not isinstance(salary, dict):
            continue
        details = _norm(salary.get("bonus_details"))
        # the remarks speak of other things too: only from the word 賞与 on
        remarks = _norm(salary.get("remarks"))
        hit = BONUS_WORD.search(remarks)
        months = bonus_months(details) or (bonus_months(remarks[hit.start():hit.start() + 120]) if hit else None)
        times = TIMES.search(details)
        got = {"months": months, "times": float(times.group(1)) if times else None, "posting": p["title"]}
        if months:
            return got
        if got["times"] and best is None:
            best = got
    return best


def message_pay(texts: list[str]) -> dict | None:
    """The monthly pay the company itself writes in the offer's title or messages (「月給30万～」「初任給：月給26.5万円」), the
    lowest where there are several -> {monthly, text: the words it stands in}"""
    found = []
    for text in texts:
        for line in _norm(text).splitlines():
            for m in PAY_WORD.finditer(line):
                a = AMOUNT.search(line, m.end(), m.end() + 16)
                if not a or NOT_BASE.search(line[max(0, m.start() - 6):a.end() + 3]):
                    continue
                yen = float(a.group(1)) * 10_000 if a.group(1) else float(a.group(2).replace(",", ""))
                if MONTHLY_RANGE[0] <= yen <= MONTHLY_RANGE[1]:
                    found.append({"monthly": yen, "text": line[m.start():a.end() + 2].strip()})
    return min(found, key=lambda f: f["monthly"], default=None)


MIN_HIRES = 5  # fewer hires than this over the years: one person leaving would decide the rate


def early_turnover(rows) -> dict | None:
    """新卒採用者数 / 離職者数 by year (青少年雇用情報, on マイナビ and the like) -> {rate %, hired, left, years}: how many of
    the last three years' new-grad hires have left so far."""
    years = {}
    for r in rows if isinstance(rows, list) else []:
        if not isinstance(r, dict):
            continue
        year, hired, left = r.get("year"), r.get("hired"), r.get("left")
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (year, hired, left)) and 0 <= left <= hired and hired:
            years.setdefault(int(year), (hired, left))
    last = sorted(years, reverse=True)[:3]
    hired, left = sum(years[y][0] for y in last), sum(years[y][1] for y in last)
    if hired < MIN_HIRES:
        return None
    return {"rate": round(left * 100 / hired, 1), "hired": int(hired), "left": int(left), "years": sorted(last)}
