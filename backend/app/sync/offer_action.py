"""Answers an offer on its site: 承認 / 受諾 (approve) or 辞退 (decline), on OfferBox and TechOffer; on OfferBox an approved
offer can also be given up later: オファー承認の取り消し (cancel).
Run as ``python -m app.sync.offer_action``.

What to do comes through OFFER_ACTION (JSON: source, external_id, action, choice (approve: the answer the site asks for),
reasons [{value, details}] (decline), cancel {contact, reason} (cancel, see CANCEL), detail (the free text / message)); the
result is reported like a scraper's (see browser.py). Fitted to the pages as they were on 2026-12-02:

OfferBox
- offer page  /v2/soffer/offerapprove/<id>: 「承認する」(#gtm_offer_approve_button_click) opens #modal-message-confirm, whose
  form posts to /v2/soffer/approve/<id> with OfferBox's fixed thank-you line (message_confirm) when its 承認する
  (#form_approve) is pressed.
- decline page /v2/soffer/decline/<id>: #decline-form with the reason radios (REASON, one, required) and
  declined_description; the 辞退する button opens #declineModal, whose OK (#decline-submit-button) submits the form.
- cancel page  /v2/soffer/offercancel/<id> (fitted 2026-12-24), linked from the offer page as 「オファー承認の取り消し」 while the
  offer is approved; it leads back to the list once it is not. Its form posts to itself: MESSAGE (required, sent to the
  company), the radios COMPANY_CONTACT and CANCEL_REASON (required, not shown to the company) with the checkboxes and text
  boxes of CANCEL opening under them. #submit-btn asks 「オファー承認を取り消します。よろしいですか？」 with a native confirm().

TechOffer (a Next.js app; its data comes from api.techoffer.jp)
- 「受諾にすすむ」 on /offer/<id> opens a panel ([data-testid=accept-sticky]): the answer radios name=level (0 = 選考に進みたい,
  1 = まずは話を聞いてみたい), an optional message ([data-testid=accept-message-area]) and 受諾する
  ([data-testid=accept-send-button]), which asks 「オファーを受諾します。よろしいですか？」 (confirm 送信する) and posts api
  /offer/nuser/update. Afterwards the offer's isOfferAccept is set.
- the 辞退する button of /offer/<id> leads to /offer/<id>/questionnaire (after a one-time "maybe hold it?" modal, which
  opening the questionnaire directly skips). There: reasons n_refuse_reasons[] (several, at least one); each but その他
  opens its details n_refuse_reasons_item[] (radio or checkbox, at least one required); その他 and a 「その他（自由記述）」
  detail open an optional textarea. 「オファーを辞退する」 asks 「オファーを辞退します。よろしいですか？」 (SweetAlert2,
  confirm 辞退する), then posts api /offer/nuser/refuse.
- the offer's own fetch (/offer/nuser/fetch?offer_id=) tells its state: isOfferUnread / isOfferRead / isOfferHold = waiting
  for an answer, isOfferRefuse = declined.

An offer that is not waiting for an answer any more is left alone. Whenever a page does not look as expected nothing is
pressed, and a screenshot is kept next to the database ({source}_action_failed.png).
"""
import json
import os

from playwright.sync_api import Page

from ..database import DATA_DIR
from . import offerbox, techoffer
from .browser import SyncError, main

OB_APPROVE_PAGE = f"{offerbox.BASE}/v2/soffer/offerapprove/{{id}}"
OB_DECLINE_PAGE = f"{offerbox.BASE}/v2/soffer/decline/{{id}}"
OB_CANCEL_PAGE = f"{offerbox.BASE}/v2/soffer/offercancel/{{id}}"
OB_APPROVE_BUTTON = "#gtm_offer_approve_button_click"
TO_OFFER_PAGE = f"{techoffer.BASE}/offer/{{id}}"
TO_QUESTIONNAIRE = f"{techoffer.BASE}/offer/{{id}}/questionnaire"
TO_DETAIL_API = "/offer/nuser/fetch?offer_id="
TO_REFUSE_API = "/offer/nuser/refuse"
TO_OTHER_DETAIL = "その他（自由記述）"

# 辞退理由 per site. multi: several reasons may be chosen. Each reason: value (what the form takes), label, details (what
# opens under it; one at least must be chosen when there are any), detail_multi (checkboxes rather than radios), text
# (text: "always" = a free text box is always there; "other" = only once a reason or detail in text_values is chosen).
REASONS = {
    "offerbox": {"multi": False, "text": "always", "items": [
        {"value": v, "label": label, "details": [], "detail_multi": False} for v, label in (
            ("3", "志望業界ではない"), ("6", "志望職種ではない"), ("7", "志望勤務地ではない"),
            ("14", "企業規模や上場区分が希望と合わない"), ("15", "企業理念や社風に魅力を感じない"),
            ("16", "希望する待遇ではない（給与・休日・就業時間）"), ("17", "オファーされた理由が分からない"),
            ("18", "企業や業務内容の情報が不十分で分からない"), ("19", "選考を受けたことがある・他サイトで受けている"),
            ("20", "提示された日程が合わない"), ("21", "就活終了予定"), ("9", "その他"))]},
    "techoffer": {"multi": True, "text": "other", "text_values": ["その他", TO_OTHER_DETAIL], "items": [
        {"value": "希望業界ではない", "detail_multi": False,
         "details": ["希望業界が絞られてきた", "希望業界が変わった", "希望業界ではない", "知らない業界である", TO_OTHER_DETAIL]},
        {"value": "希望職種ではない", "detail_multi": False,
         "details": ["希望職種が絞られてきた", "希望職種が変わった", "希望職種ではない", "入社してから自分の適性に合わせて配属を決めてほしい",
                     TO_OTHER_DETAIL]},
        {"value": "企業規模が合わない", "detail_multi": False,
         "details": ["希望が絞られてきた", "希望が変わった", "希望の企業規模ではない", TO_OTHER_DETAIL]},
        {"value": "企業選びの軸と異なる", "detail_multi": True,
         "details": ["希望の企業選びの軸が変わった", "福利厚生が充実していない", "地元で働きたい", TO_OTHER_DETAIL]},
        {"value": "キーワードが合わない", "detail_multi": False,
         "details": ["そのキーワードに自信がない", "関連性が低い", "就職後活かそうとしているキーワードでない", "関連しないキーワードだった",
                     TO_OTHER_DETAIL]},
        {"value": "自分には合わないと感じた", "detail_multi": True,
         "details": ["研究分野と合わない", "事業内容が合わない", "職場環境が合わない", "拠点が合わない", "雰囲気が合わなそう", TO_OTHER_DETAIL]},
        {"value": "今の就活フェーズに合わないオファーだった", "detail_multi": True,
         "details": ["既に就活が終了している", "学業（研究・論文）が忙しすぎてそれどころではない", "今はもう選考企業を絞っている",
                     "同業他社の選考を受けている/受ける予定", TO_OTHER_DETAIL]},
        {"value": "選考を受けたことがある/受けている", "detail_multi": False,
         "details": ["すでに別ルートで選考を受けていて選考中", "すでに別ルートで選考を受けていて選考終了"]},
        {"value": "その他", "detail_multi": False, "details": []},
    ]},
}
for _item in REASONS["techoffer"]["items"]:
    _item["label"] = _item["value"]

# 承認 / 受諾 per site: label = the site's word for it, choices = the answer the site asks for (the first is its default), message = a message can go with it
APPROVE = {
    "offerbox": {"label": "承認する", "choices": [], "message": False},  # OfferBox sends its own fixed thank-you line
    "techoffer": {"label": "受諾する", "choices": [{"value": "0", "label": "選考に進みたい"}, {"value": "1", "label": "まずは話を聞いてみたい"}],
                  "message": True},
}
TO_ACCEPT_API = "/offer/nuser/update"

# 承認の取り消し per site (only where the site has it): the message to the company is required, then two questions, contact and
# reason, each answered with one item. name = the radios' name on the form; an item: value (what the radio takes), label,
# details (checkboxes that open under it, value = their name; one at least must be chosen here when there are any), text = the
# text box that opens for 「その他（自由記述）」, text_for = the detail that opens it ('' = the item itself).
# after_contact: the item is only offered when the contact question was answered はい (CONTACT_YES).
CONTACT_YES = "1"


def _item(value: str, label: str, details: tuple = (), text: str = "", text_for: str = "", after_contact: bool = False) -> dict:
    return {"value": value, "label": label, "details": [{"value": v, "label": d} for v, d in details],
            "text": text, "text_for": text_for, "after_contact": after_contact}


CANCEL = {
    "offerbox": {
        "contact": {"name": "COMPANY_CONTACT", "items": [
            _item(CONTACT_YES, "はい", (
                ("KIND_OF_CONTACT_INTERVIEW", "面談・面接（web開催も含む）"), ("KIND_OF_CONTACT_INFORMATION_SESSION", "説明会"),
                ("KIND_OF_CONTACT_DOCUMENT_SCREENING", "書類選考"), ("KIND_OF_CONTACT_INTERN", "インターン"),
                ("KIND_OF_CONTACT_OTHER", "その他（自由記述）")), "KIND_OF_CONTACT_OTHER_TEXT", "KIND_OF_CONTACT_OTHER"),
            _item("2", "いいえ")]},
        "reason": {"name": "CANCEL_REASON", "items": [
            _item("1", "不採用となったため"),
            _item("2", "他の企業の選考を優先したいため"),
            _item("3", "自分には合わないと感じたため", (
                ("NOT_FIT_POINT_WORK_CONDITION", "条件面（待遇、勤務時間、勤務地、福利厚生）"),
                ("NOT_FIT_POINT_CORPORATE_CULTURE", "企業の社風/企業文化"), ("NOT_FIT_POINT_PERSONALITY", "社内の人間関係/担当者の人柄"),
                ("NOT_FIT_POINT_BUSINESS_CONTENT", "業務内容"),
                ("NOT_FIT_POINT_BUSINESS_STABILITY_AND_GROWTH_POTENTIAL", "事業の安定性/成長性"),
                ("NOT_FIT_POINT_CAN_NOT_EXPECT_MY_OWN_GROWTH", "自らの成長が期待できない"),
                ("NOT_FIT_POINT_OTHER", "その他（自由記述）")), "NOT_FIT_POINT_OTHER_TEXT", "NOT_FIT_POINT_OTHER", after_contact=True),
            _item("4", "連絡が遅いため"),
            _item("5", "音信不通になったため"),
            _item("6", "その他（自由記述）", text="CANCEL_REASON_OTHER_TEXT")]},
    },
}

WAIT_PAGE = 10  # seconds a page gets to draw its buttons / dialog
WAIT_POST = 30_000  # ms the site gets to answer the form


def check_reasons(source: str, picks: list[dict]) -> str | None:
    """None when the chosen reasons fit the site's form, else an error code (offer_action.*)."""
    site = REASONS.get(source)
    if not site or not picks or (not site["multi"] and len(picks) != 1):
        return "offer_action.bad_reason"
    items = {i["value"]: i for i in site["items"]}
    if len({p.get("value") for p in picks}) != len(picks):
        return "offer_action.bad_reason"
    for p in picks:
        item = items.get(p.get("value"))
        details = p.get("details") or []
        if item is None or len(set(details)) != len(details) or any(d not in item["details"] for d in details):
            return "offer_action.bad_reason"
        if item["details"] and not details:
            return "offer_action.need_details"
        if len(details) > 1 and not item["detail_multi"]:
            return "offer_action.bad_reason"
    return None


def cancel_item(source: str, question: str, answer: dict) -> dict | None:
    items = CANCEL.get(source, {}).get(question, {}).get("items", [])
    return next((i for i in items if i["value"] == (answer or {}).get("value")), None)


def opens_text(item: dict, details: list[str]) -> bool:
    """Whether the text box of a CANCEL item is open for these details."""
    return bool(item["text"]) and (not item["text_for"] or item["text_for"] in details)


def check_cancel(source: str, answers: dict, message: str) -> str | None:
    """None when message and answers {contact, reason: {value, details, text}} fit the site's form, else an error code."""
    if source not in CANCEL:
        return "offer_action.unsupported"
    if not message.strip():
        return "offer_action.need_message"
    for question, code in (("contact", "offer_action.need_contact"), ("reason", "offer_action.bad_cancel_reason")):
        answer = answers.get(question) or {}
        details = answer.get("details") or []
        item = cancel_item(source, question, answer)
        if item is None or (item["after_contact"] and answers["contact"]["value"] != CONTACT_YES):
            return code
        if len(set(details)) != len(details) or not set(details) <= {d["value"] for d in item["details"]}:
            return code
        if item["details"] and not details:
            return "offer_action.need_cancel_details"
        if opens_text(item, details) and not (answer.get("text") or "").strip():
            return "offer_action.need_cancel_text"
    return None


def takes_text(source: str, picks: list[dict]) -> bool:
    """Whether the site's form has a free text box for these reasons."""
    site = REASONS.get(source) or {}
    if site.get("text") == "always":
        return True
    values = set(site.get("text_values") or ())
    return any(p.get("value") in values or values & set(p.get("details") or ()) for p in picks)


def describe_reasons(source: str, picks: list[dict]) -> str:
    """'希望業界ではない（希望業界が変わった）、その他' for the timeline."""
    labels = {i["value"]: i["label"] for i in REASONS.get(source, {}).get("items", [])}
    return "、".join(labels.get(p["value"], p["value"]) + (f"（{'・'.join(p['details'])}）" if p.get("details") else "")
                    for p in picks)


def visible(page: Page, selector: str, seconds: int = WAIT_PAGE):
    """The element once it is visible, None when it does not show up."""
    loc = page.locator(selector).first
    try:
        loc.wait_for(state="visible", timeout=seconds * 1000)
        return loc
    except Exception:  # not there (offer already answered, page changed …)
        return None


def tick(input_loc, site: str) -> None:
    """Checks a radio / checkbox whose input is hidden behind a styled icon: clicks its label, as a person would."""
    if not input_loc.is_checked():
        input_loc.locator("xpath=ancestor::label[1]").click()
    if not input_loc.is_checked():
        raise SyncError("offer_action.form_not_found", site=site)


# ---------- OfferBox ----------

def ob_submit(page: Page, button, path: str, offer_id: str, gone: str = OB_APPROVE_BUTTON,
              still_there: str = "offer_action.unconfirmed") -> None:
    """Presses the button that submits the form and checks the site took it: the form posts to ``path``, and afterwards the
    offer page has no ``gone`` any more (its 承認 / 辞退 buttons; the 承認の取り消し link), else ``still_there`` is raised."""
    try:
        with page.expect_response(lambda r: r.request.method == "POST" and path in r.url, timeout=WAIT_POST) as info:
            button.click()
        status = info.value.status
    except Exception as e:  # no answer to the post: it may or may not have gone through
        raise SyncError("offer_action.unconfirmed", site="OfferBox") from e
    if status >= 400:
        raise SyncError("offer_action.rejected", site="OfferBox", status=status)
    page.wait_for_load_state("load", timeout=45000)
    page.goto(OB_APPROVE_PAGE.format(id=offer_id), wait_until="load", timeout=45000)
    if visible(page, gone, 3):
        raise SyncError(still_there, site="OfferBox")


def ob_approve(page: Page, offer_id: str, choice: str, message: str) -> None:
    page.goto(OB_APPROVE_PAGE.format(id=offer_id), wait_until="load", timeout=45000)
    opener = visible(page, OB_APPROVE_BUTTON)
    if opener is None:
        raise SyncError("offer_action.not_waiting", site="OfferBox")
    opener.click()
    button = visible(page, "#modal-message-confirm #form_approve")
    if button is None:
        raise SyncError("offer_action.form_not_found", site="OfferBox")
    ob_submit(page, button, f"/soffer/approve/{offer_id}", offer_id)


def ob_decline(page: Page, offer_id: str, picks: list[dict], detail: str) -> None:
    page.goto(OB_DECLINE_PAGE.format(id=offer_id), wait_until="load", timeout=45000)
    if f"/soffer/decline/{offer_id}" not in page.url:  # sent back to the list: nothing to decline
        raise SyncError("offer_action.not_waiting", site="OfferBox")
    form = visible(page, "#decline-form")
    radio = page.locator(f"#decline-form input[name=REASON][value='{picks[0]['value']}']")
    if form is None or radio.count() != 1:
        raise SyncError("offer_action.form_not_found", site="OfferBox")
    tick(radio, "OfferBox")
    if detail:
        box = page.locator("#decline-form textarea[name=declined_description]")
        if box.count() != 1:
            raise SyncError("offer_action.form_not_found", site="OfferBox")
        box.fill(detail)
    opener = visible(page, "button[data-target='#declineModal']")
    if opener is None:
        raise SyncError("offer_action.form_not_found", site="OfferBox")
    opener.click()
    ok = visible(page, "#declineModal #decline-submit-button")
    if ok is None:
        raise SyncError("offer_action.form_not_found", site="OfferBox")
    ob_submit(page, ok, f"/soffer/decline/{offer_id}", offer_id)


def ob_fill(page: Page, selector: str, text: str) -> None:
    box = visible(page, selector, 3)
    if box is None or not box.is_enabled():
        raise SyncError("offer_action.form_not_found", site="OfferBox")
    box.fill(text)


def ob_cancel(page: Page, offer_id: str, answers: dict, message: str) -> None:
    path = f"/soffer/offercancel/{offer_id}"
    page.goto(OB_CANCEL_PAGE.format(id=offer_id), wait_until="load", timeout=45000)
    if path not in page.url:  # sent back to the list: not approved (any more)
        raise SyncError("offer_action.not_approved", site="OfferBox")
    form = f"form[action$='{path}']"
    button = visible(page, f"{form} #submit-btn")
    if button is None:
        raise SyncError("offer_action.form_not_found", site="OfferBox")
    ob_fill(page, f"{form} textarea[name=MESSAGE]", message)
    # contact first: はい shows one more reason, and changing it clears what is under it
    for question in ("contact", "reason"):
        answer, item = answers[question], cancel_item("offerbox", question, answers[question])
        details = answer.get("details") or []
        inputs = [f"input[name={CANCEL['offerbox'][question]['name']}][value='{item['value']}']", *(f"input[name={d}]" for d in details)]
        for selector in inputs:
            field = page.locator(f"{form} {selector}")
            if field.count() != 1 or visible(page, f"{form} label:has({selector})", 3) is None:
                raise SyncError("offer_action.form_not_found", site="OfferBox")
            tick(field, "OfferBox")
        if opens_text(item, details):
            ob_fill(page, f"{form} textarea[name={item['text']}]", answer["text"].strip())

    asked = []

    def confirm(dialog) -> None:  # the page's own confirm(); Playwright would answer it with キャンセル
        asked.append("取り消します" in dialog.message)
        dialog.accept() if asked[-1] else dialog.dismiss()

    page.on("dialog", confirm)
    try:
        ob_submit(page, button, path, offer_id, gone=f"a[href*='{path}']", still_there="offer_action.not_cancelled")
    except SyncError as e:
        if asked and not any(asked):  # another question than the one expected: answered no, nothing was sent
            raise SyncError("offer_action.form_not_found", site="OfferBox") from e
        raise
    finally:
        page.remove_listener("dialog", confirm)
    if f"/soffer/offerapprove/{offer_id}" not in page.url:  # not the offer page: a missing link proves nothing there
        raise SyncError("offer_action.unconfirmed", site="OfferBox")


# ---------- TechOffer ----------

def to_offer_state(page: Page, url: str, offer_id: str) -> dict:
    """Opens ``url`` (a page of the offer) and returns the offer's own fetch: its isOffer* flags."""
    try:
        with page.expect_response(lambda r: TO_DETAIL_API + offer_id in r.url and r.ok, timeout=30000) as info:
            page.goto(url, wait_until="load", timeout=45000)
        return info.value.json().get("result") or {}
    except Exception as e:  # the page did not load the offer (gone, login lost …)
        raise SyncError("offer_action.form_not_found", site="TechOffer") from e


def to_waiting(state: dict) -> bool:
    return not state.get("isOfferRefuse") and any(state.get(k) for k in ("isOfferUnread", "isOfferRead", "isOfferHold"))


def to_decline(page: Page, offer_id: str, picks: list[dict], detail: str) -> None:
    state = to_offer_state(page, TO_QUESTIONNAIRE.format(id=offer_id), offer_id)
    if not to_waiting(state):
        raise SyncError("offer_action.not_waiting", site="TechOffer")
    if visible(page, "input[name='n_refuse_reasons[]']", WAIT_PAGE) is None and \
            page.locator("input[name='n_refuse_reasons[]']").count() == 0:
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    for pick in picks:
        parent = page.locator(f"input[name='n_refuse_reasons[]'][value='{pick['value']}']")
        if parent.count() != 1:
            raise SyncError("offer_action.form_not_found", site="TechOffer")
        tick(parent, "TechOffer")
        page.wait_for_timeout(400)
        field = parent.locator("xpath=ancestor::li[1]/..")  # the reason's own block: its details open in here
        for value in pick.get("details") or []:
            item = field.locator(f"input[name='n_refuse_reasons_item[]'][value='{value}']")
            try:
                item.first.wait_for(state="attached", timeout=5000)
            except Exception:
                pass
            if item.count() != 1:
                raise SyncError("offer_action.form_not_found", site="TechOffer")
            tick(item, "TechOffer")
            page.wait_for_timeout(300)
    if detail:  # the optional 「理由を教えてください」 boxes that opened (その他 / その他（自由記述）)
        boxes = [b for b in page.locator("textarea").all() if b.is_visible()]
        if not boxes:
            raise SyncError("offer_action.form_not_found", site="TechOffer")
        for box in boxes:
            box.fill(detail)
    if page.get_by_text("詳細を選択してください").count():
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    button = page.locator("button", has_text="オファーを辞退する")
    if button.count() != 1 or not button.is_visible():
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    button.click()
    confirm = visible(page, ".swal2-popup .swal2-confirm")
    if confirm is None or "辞退" not in confirm.inner_text() or "辞退します" not in page.locator(".swal2-popup").inner_text():
        if page.get_by_text("詳細を選択してください").count():
            raise SyncError("offer_action.need_details")
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    try:
        with page.expect_response(lambda r: r.request.method == "POST" and TO_REFUSE_API in r.url, timeout=WAIT_POST) as info:
            confirm.click()
        status = info.value.status
    except Exception as e:
        raise SyncError("offer_action.unconfirmed", site="TechOffer") from e
    if status >= 400:
        raise SyncError("offer_action.rejected", site="TechOffer", status=status)
    page.wait_for_timeout(1500)
    if not to_offer_state(page, TO_OFFER_PAGE.format(id=offer_id), offer_id).get("isOfferRefuse"):
        raise SyncError("offer_action.unconfirmed", site="TechOffer")


def to_approve(page: Page, offer_id: str, choice: str, message: str) -> None:
    if not to_waiting(to_offer_state(page, TO_OFFER_PAGE.format(id=offer_id), offer_id)):
        raise SyncError("offer_action.not_waiting", site="TechOffer")
    opener = page.locator("button", has_text="受諾にすすむ").first
    try:
        opener.wait_for(state="visible", timeout=WAIT_PAGE * 1000)
    except Exception as e:
        raise SyncError("offer_action.form_not_found", site="TechOffer") from e
    opener.click()
    panel = visible(page, "[data-testid=accept-sticky]")
    if panel is None:
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    radio = panel.locator(f"input[name=level][value='{choice}']")
    if radio.count() != 1:
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    tick(radio, "TechOffer")
    if message:
        box = panel.locator("[data-testid=accept-message-area]")
        if box.count() != 1:
            raise SyncError("offer_action.form_not_found", site="TechOffer")
        box.fill(message)
    send = panel.locator("[data-testid=accept-send-button]")
    if send.count() != 1 or not send.is_visible():
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    send.click()
    confirm = visible(page, ".swal2-popup .swal2-confirm")
    if confirm is None or "受諾します" not in page.locator(".swal2-popup").first.inner_text():
        raise SyncError("offer_action.form_not_found", site="TechOffer")
    try:
        with page.expect_response(lambda r: r.request.method == "POST" and TO_ACCEPT_API in r.url, timeout=WAIT_POST) as info:
            confirm.click()
        status = info.value.status
    except Exception as e:
        raise SyncError("offer_action.unconfirmed", site="TechOffer") from e
    if status >= 400:
        raise SyncError("offer_action.rejected", site="TechOffer", status=status)
    page.wait_for_timeout(1500)
    if not to_offer_state(page, TO_OFFER_PAGE.format(id=offer_id), offer_id).get("isOfferAccept"):
        raise SyncError("offer_action.unconfirmed", site="TechOffer")


# ---------- run ----------

SITES = {
    "offerbox": {"profile": "offerbox_profile", "start": f"{offerbox.BASE}/v2/sindex", "base": offerbox.BASE,
                 "markers": offerbox.LOGIN_MARKERS, "label": "OfferBox",
                 "approve": ob_approve, "decline": ob_decline, "cancel": ob_cancel},
    "techoffer": {"profile": "techoffer_profile", "start": techoffer.OFFER_URL, "base": techoffer.BASE,
                  "markers": techoffer.LOGIN_MARKERS, "label": "TechOffer",
                  "approve": to_approve, "decline": to_decline},
}


def reader(job: dict):
    def read(page: Page) -> list[dict]:
        site = SITES[job["source"]]
        offer_id = str(job["external_id"])
        try:
            if job["action"] == "approve":
                choices = [c["value"] for c in APPROVE[job["source"]]["choices"]]
                choice = str(job.get("choice") or (choices[0] if choices else ""))
                if choices and choice not in choices:
                    raise SyncError("offer_action.bad_choice")
                message = (job.get("detail") or "").strip() if APPROVE[job["source"]]["message"] else ""
                site["approve"](page, offer_id, choice, message)
            elif job["action"] == "cancel":
                answers, message = job.get("cancel") or {}, (job.get("detail") or "").strip()
                if code := check_cancel(job["source"], answers, message):
                    raise SyncError(code)
                site["cancel"](page, offer_id, answers, message)
            else:
                picks = job.get("reasons") or []
                if code := check_reasons(job["source"], picks):
                    raise SyncError(code)
                site["decline"](page, offer_id, picks, (job.get("detail") or "").strip())
        except Exception:
            try:
                page.screenshot(path=str(DATA_DIR / f"{job['source']}_action_failed.png"), full_page=True)
            except Exception:  # the page is gone too
                pass
            raise
        return [{"done": True}]

    return read


if __name__ == "__main__":
    action = json.loads(os.environ["OFFER_ACTION"])
    chosen = SITES[action["source"]]
    main(chosen["profile"], chosen["start"], chosen["base"], chosen["markers"], reader(action), chosen["label"])
