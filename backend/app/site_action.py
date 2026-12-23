"""Answering an offer on its site: 承認 / 受諾 (approve) and 辞退 (decline), on OfferBox and TechOffer; on OfferBox also giving
up an offer approved before: 承認の取り消し (cancel).

The page asks for it once the user confirmed; it is queued in the outbox (kind 'approve' / 'decline' / 'cancel'; subject =
the answer chosen for approve, the 辞退理由 as JSON [{value, details}], or the answers of a cancel as JSON {contact, reason};
body = the message / free text) and done in the background by Chrome (sync/offer_action.py), like a reply. Like a reply it is
never repeated by itself: one that could not be confirmed is marked failed, since it may have gone through.
"""
import json
import sqlite3
import threading

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from .database import add_coded_event, get_db, now_iso
from .outbox import Busy, dispatch_due, get_offer_row, outbox_dict, run_chrome
from .schemas import APPROVED_LABELS, WAITING_LABELS, can_move
from .sync import JOBS
from .sync.base import RUNNING, claim_profile, release_profile
from .sync.offer_action import (APPROVE, CANCEL, REASONS, cancel_item, check_cancel, check_reasons, describe_reasons, opens_text,
                                takes_text)

router = APIRouter(prefix="/api")

ACTION_MODULE = "app.sync.offer_action"
# site -> what can be done there, and the external_status of an offer that waits for an answer
SITES = {
    "offerbox": {"actions": ("approve", "decline", "cancel"), "waiting": WAITING_LABELS["offerbox"]},
    "techoffer": {"actions": ("approve", "decline"), "waiting": WAITING_LABELS["techoffer"]},
}
NEW_STATE = {  # (site, action) -> (external_status the site shows afterwards, status here)
    ("offerbox", "approve"): ("承認済み", "interviewing"),
    ("offerbox", "decline"): ("辞退", "declined"),
    ("offerbox", "cancel"): ("オファー承認の取り消し", "declined"),
    ("techoffer", "approve"): ("受諾済み", "interviewing"),
    ("techoffer", "decline"): ("辞退", "declined"),
}
KINDS = ("approve", "decline", "cancel")
EVENTS = {"approve": "events.offer_approved", "decline": "events.offer_declined", "cancel": "events.offer_cancelled"}
OPEN_BEFORE_APPROVE = ("new", "reviewing")  # an approved offer moves on to 选考中 only from these


class ReasonPick(BaseModel):
    value: str = Field(max_length=100)
    details: list[str] = Field(default_factory=list, max_length=10)


class CancelAnswer(BaseModel):
    value: str = Field("", max_length=10)
    details: list[str] = Field(default_factory=list, max_length=10)
    text: str = Field("", max_length=1000)


class SiteActionIn(BaseModel):
    action: Literal["approve", "decline", "cancel"]
    choice: str = Field("", max_length=10)  # approve: the answer the site asks for (offer_action.APPROVE), '' = its default
    reasons: list[ReasonPick] = Field(default_factory=list, max_length=12)  # decline: see offer_action.REASONS
    contact: CancelAnswer = Field(default_factory=CancelAnswer)  # cancel: see offer_action.CANCEL
    reason: CancelAnswer = Field(default_factory=CancelAnswer)
    detail: str = Field("", max_length=2000)  # free text / message shown to the company


def waiting(offer) -> bool:
    labels = SITES.get(offer["external_source"], {}).get("waiting", ())
    return any(k in (offer["external_status"] or "") for k in labels)


def cancelable(offer) -> bool:
    """Approved on its site, where that can still be taken back."""
    source = offer["external_source"]
    return source in CANCEL and any(k in (offer["external_status"] or "") for k in APPROVED_LABELS[source])


def choice_label(source: str, value: str) -> str:
    """The label of the answer chosen for an approve ('' where the site asks for none)."""
    return next((c["label"] for c in APPROVE.get(source, {}).get("choices", []) if c["value"] == value), "")


def stored_reasons(subject: str) -> list[dict]:
    """The outbox subject of a decline: JSON [{value, details}]; the first OfferBox release stored the bare REASON value."""
    if not subject:
        return []
    try:
        picks = json.loads(subject)
        if isinstance(picks, list):
            return picks
    except ValueError:
        pass
    return [{"value": subject, "details": []}]


def cancel_reason(source: str, subject: str) -> dict:
    """The reason of a cancel (outbox subject) in the site's words: {label, details}."""
    answer = json.loads(subject)["reason"]
    item = cancel_item(source, "reason", answer) or {"label": answer["value"], "details": []}
    return {"label": item["label"], "details": [d["label"] for d in item["details"] if d["value"] in answer["details"]]}


def reason_text(reason: dict) -> str:
    return reason["label"] + (f"（{'・'.join(reason['details'])}）" if reason["details"] else "")


def check_site(offer) -> str:
    source = offer["external_source"]
    if source not in SITES or not offer["external_id"]:
        raise HTTPException(400, detail={"code": "offer_action.unsupported"})
    return source


def latest(db: sqlite3.Connection, offer_id: int):
    row = db.execute(
        f"SELECT * FROM outbox WHERE offer_id = ? AND kind IN ({','.join('?' * len(KINDS))}) ORDER BY id DESC LIMIT 1",
        (offer_id, *KINDS)).fetchone()
    return outbox_dict(row) if row else None


@router.get("/offers/{offer_id}/site-action")
def get_site_action(offer_id: int, db: sqlite3.Connection = Depends(get_db)):
    """What the page needs for the 承認 / 辞退 card: whether the offer can be answered, the reasons, the last action."""
    offer = get_offer_row(db, offer_id)
    source = offer["external_source"]
    supported = source in SITES and bool(offer["external_id"])
    last = latest(db, offer_id)
    if last and last["kind"] == "cancel":
        last["cancel_reason"] = cancel_reason(source, last["subject"])
        last["reasons_text"] = reason_text(last["cancel_reason"])
    elif last:
        last["reasons_text"] = describe_reasons(source, stored_reasons(last["subject"])) if last["kind"] == "decline" \
            else choice_label(source, last["subject"])
    return {
        "supported": supported,
        "waiting": supported and waiting(offer),
        "cancelable": supported and cancelable(offer),
        "site": JOBS[source].label if supported else "",
        "actions": list(SITES[source]["actions"]) if supported else [],
        "decline": REASONS.get(source) if supported else None,
        "approve": APPROVE.get(source) if supported else None,
        "cancel": CANCEL.get(source) if supported else None,
        "last": last,
    }


@router.post("/offers/{offer_id}/site-action", status_code=201)
def create_site_action(offer_id: int, payload: SiteActionIn, db: sqlite3.Connection = Depends(get_db)):
    offer = get_offer_row(db, offer_id)
    check_site(offer)
    if payload.action not in SITES[offer["external_source"]]["actions"]:
        raise HTTPException(400, detail={"code": "offer_action.unsupported"})
    if payload.action == "cancel":
        if not cancelable(offer):
            raise HTTPException(409, detail={"code": "offer_action.not_approved_here"})
        answers = {"contact": payload.contact.model_dump(), "reason": payload.reason.model_dump()}
        if code := check_cancel(offer["external_source"], answers, payload.detail):
            raise HTTPException(422, detail={"code": code})
    elif not waiting(offer):
        raise HTTPException(409, detail={"code": "offer_action.not_waiting_here"})
    picks = [p.model_dump() for p in payload.reasons] if payload.action == "decline" else []
    if payload.action == "decline" and (code := check_reasons(offer["external_source"], picks)):
        raise HTTPException(422, detail={"code": code})
    last = latest(db, offer_id)
    if last and last["status"] in ("pending", "sending"):
        raise HTTPException(409, detail={"code": "offer_action.in_progress"})
    approve = APPROVE[offer["external_source"]]
    if payload.action == "approve":
        choices = [c["value"] for c in approve["choices"]]
        choice = payload.choice or (choices[0] if choices else "")
        if choices and choice not in choices:
            raise HTTPException(422, detail={"code": "offer_action.bad_choice"})
        reason = choice
    elif payload.action == "cancel":
        for question, answer in answers.items():  # a text only where its box is open
            if not opens_text(cancel_item(offer["external_source"], question, answer), answer["details"]):
                answer["text"] = ""
        reason = json.dumps(answers, ensure_ascii=False)
    else:
        reason = json.dumps(picks, ensure_ascii=False) if picks else ""
    # text only where the site's form has a box for it (TechOffer: その他 / その他（自由記述）; 受諾 message)
    if payload.action == "decline":
        detail = payload.detail.strip() if takes_text(offer["external_source"], picks) else ""
    elif payload.action == "cancel":
        detail = payload.detail.strip()  # the message to the company
    else:
        detail = payload.detail.strip() if approve["message"] else ""
    now = now_iso()
    outbox_id = db.execute(
        "INSERT INTO outbox (offer_id, kind, subject, body, send_at, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (offer_id, payload.action, reason, detail, now, now)).lastrowid
    db.commit()
    threading.Thread(target=dispatch_due, daemon=True).start()
    return outbox_dict(db.execute("SELECT * FROM outbox WHERE id = ?", (outbox_id,)).fetchone())


def deliver_site_action(db: sqlite3.Connection, row) -> None:
    """Called by outbox.deliver: runs Chrome, then writes the offer's new state. Raises SendError / Busy like a reply."""
    offer = get_offer_row(db, row["offer_id"])
    source = check_site(offer)
    if JOBS[source].snapshot()["state"] in RUNNING or not claim_profile(source):
        raise Busy
    job = {"source": source, "external_id": str(offer["external_id"]), "action": row["kind"],
           "choice": row["subject"] if row["kind"] == "approve" else "",
           "reasons": stored_reasons(row["subject"]) if row["kind"] == "decline" else [],
           "cancel": json.loads(row["subject"]) if row["kind"] == "cancel" else {}, "detail": row["body"]}
    try:
        run_chrome(db, source, ACTION_MODULE, f"{source}_action.log", {"OFFER_ACTION": json.dumps(job, ensure_ascii=False)})
    finally:
        release_profile(source)

    external, status = NEW_STATE[(source, row["kind"])]
    if row["kind"] == "approve" and offer["status"] not in OPEN_BEFORE_APPROVE:
        status = offer["status"]
    elif not can_move(offer["status"], status):  # a decline / cancel never reopens an offer that already ended here
        status = offer["status"]
    now = now_iso()
    db.execute("UPDATE offers SET external_status = ?, status = ?, updated_at = ? WHERE id = ?", (external, status, now, offer["id"]))
    params = {"site": JOBS[source].label}
    if row["kind"] == "decline":
        picks = stored_reasons(row["subject"])
        params["reason"] = describe_reasons(source, picks)
        # the same reasons item by item, so the timeline can show them in the interface language (the site's words are Japanese)
        labels = {i["value"]: i["label"] for i in REASONS.get(source, {}).get("items", [])}
        params["reasons"] = [{"label": labels.get(p["value"], p["value"]), "details": p.get("details") or []} for p in picks]
    elif row["kind"] == "cancel":
        reason = cancel_reason(source, row["subject"])
        params["reason"], params["reasons"] = reason_text(reason), [reason]
    else:
        params["choice"] = choice_label(source, row["subject"])
    add_coded_event(db, offer["id"], "status", EVENTS[row["kind"]], now, params, note=row["body"][:300])
    if status != offer["status"]:
        add_coded_event(db, offer["id"], "status", "events.status_changed", now, {"from": offer["status"], "to": status})
