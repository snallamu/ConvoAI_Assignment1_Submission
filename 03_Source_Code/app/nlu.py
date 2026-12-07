"""MODULE 1 - Natural-language understanding (preprocessing, intent, entity extraction).

Deliberately rule-based: deterministic, explainable, fast, and testable offline.
An LLM fallback can be plugged in for Phase II (see docs/ARCHITECTURE.md).
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from typing import Optional

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
WEEKDAYS = {d: i for i, d in enumerate(
    ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"])}

CATEGORY_KEYWORDS = {
    "meals": ["lunch", "dinner", "breakfast", "meal", "meals", "restaurant", "coffee", "food", "snack"],
    "transport": ["taxi", "uber", "lyft", "cab", "ride", "rideshare", "bus", "train", "transit", "transport"],
    "lodging": ["hotel", "lodging", "accommodation", "airbnb", "motel", "stay"],
    "flights": ["flight", "flights", "airfare", "plane"],
    "supplies": ["supplies", "stationery", "stationary", "notebook", "printer", "toner", "office"],
}
ALCOHOL = re.compile(r"\b(alcohol|wine|beer|cocktails?|whisky|whiskey|vodka)\b", re.I)

YES = {"yes", "y", "yeah", "yep", "yup", "sure", "ok", "okay", "confirm", "submit", "correct",
       "go ahead", "looks good", "yes please", "that's right", "thats right"}
NO = {"no", "n", "nope", "nah", "no thanks", "not yet"}
CANCEL = re.compile(r"\b(cancel|never ?mind|start over|reset|forget it|stop)\b", re.I)
GREETING = re.compile(r"^(hi|hello|hey|good (morning|afternoon|evening))\b", re.I)
HELP = re.compile(r"\b(help|what can you do|how does this work)\b", re.I)
CORRECTION = re.compile(
    r"\b(actually|sorry|correction|i meant|i mean|change|changed|instead|make it|wrong|oops|typo|not)\b", re.I)

CLAIM_ID = re.compile(r"\bCLM-\d{3,}\b", re.I)
ISO_DATE = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
DAYS_AGO = re.compile(r"\b(\d{1,2}) days? ago\b", re.I)
LAST_WEEKDAY = re.compile(r"\blast (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", re.I)
DAY_MONTH = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)? (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?:,? (\d{4}))?\b", re.I)
MONTH_DAY = re.compile(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?(?:,? (\d{4}))?\b", re.I)

CUR_PREFIX = re.compile(r"(-)?\$\s?(\d[\d,]*(?:\.\d+)?)")
CUR_SUFFIX = re.compile(r"(-)?\b(\d[\d,]*(?:\.\d+)?)\s?(?:cad|dollars?|bucks)\b", re.I)
BARE_NUM = re.compile(r"(?<![\w.-])(-)?(\d[\d,]*(?:\.\d+)?)(?![\w.])")

NO_RECEIPT = re.compile(
    r"\b(no receipts?|don'?t have (?:the |a |any )?receipts?|do not have (?:the |a |any )?receipts?|"
    r"lost (?:the |my )?receipt|without (?:a )?receipts?|missing receipt|haven'?t got (?:the |a )?receipt)\b", re.I)
HAS_RECEIPT = re.compile(
    r"\b(have (?:the |a |my )?receipts?|receipts? (?:is |are )?(?:attached|ready|uploaded|available)|"
    r"with (?:a |the )?receipts?|got (?:the |a )?receipts?|attached)\b", re.I)


@dataclass
class Entities:
    category: Optional[str] = None
    amount: Optional[float] = None
    date: Optional[dt.date] = None
    date_error: Optional[str] = None
    receipt: Optional[bool] = None
    claim_id: Optional[str] = None
    yes_no: Optional[str] = None
    alcohol: bool = False

    def any_claim_entity(self) -> bool:
        return any([self.category, self.amount is not None, self.date, self.date_error,
                    self.receipt is not None])


@dataclass
class NLUResult:
    intent: str
    entities: Entities
    text: str
    scores: dict = field(default_factory=dict)


def normalize(text: str) -> str:
    """Preprocessing: unicode quotes -> ascii, collapse whitespace."""
    t = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", t).strip()


def _blank(text: str, span: tuple[int, int]) -> str:
    return text[:span[0]] + " " * (span[1] - span[0]) + text[span[1]:]


def extract_date(text: str, today: dt.date):
    """Return (date|None, error|None, span|None). Supports ISO, relative and 'D Mon [YYYY]' forms."""
    low = text.lower()
    try:
        if "day before yesterday" in low:
            i = low.index("day before yesterday")
            return today - dt.timedelta(days=2), None, (i, i + 20)
        for word, delta in (("yesterday", 1), ("today", 0)):
            if word in low:
                i = low.index(word)
                return today - dt.timedelta(days=delta), None, (i, i + len(word))
        m = ISO_DATE.search(text)
        if m:
            y, mo, d = map(int, m.groups())
            return dt.date(y, mo, d), None, m.span()
        m = DAYS_AGO.search(text)
        if m:
            return today - dt.timedelta(days=int(m.group(1))), None, m.span()
        m = LAST_WEEKDAY.search(text)
        if m:
            target = WEEKDAYS[m.group(1).lower()]
            back = (today.weekday() - target) % 7 or 7
            return today - dt.timedelta(days=back), None, m.span()
        m = DAY_MONTH.search(text)
        if m:
            d, mon, y = int(m.group(1)), MONTHS[m.group(2)[:3].lower()], m.group(3)
            return _resolve(d, mon, y, today), None, m.span()
        m = MONTH_DAY.search(text)
        if m:
            mon, d, y = MONTHS[m.group(1)[:3].lower()], int(m.group(2)), m.group(3)
            return _resolve(d, mon, y, today), None, m.span()
    except ValueError:
        m = ISO_DATE.search(text) or DAY_MONTH.search(text) or MONTH_DAY.search(text)
        return None, m.group(0) if m else text, m.span() if m else None
    return None, None, None


def _resolve(day: int, month: int, year: Optional[str], today: dt.date) -> dt.date:
    if year:
        return dt.date(int(year), month, day)
    d = dt.date(today.year, month, day)
    return d if d <= today else dt.date(today.year - 1, month, day) if (d - today).days > 180 else d


def extract_category(text: str) -> Optional[str]:
    cleaned = re.sub(r"\bnot (?:the |a |an )?\w+", " ", text.lower())  # "hotel, not the taxi"
    best, best_pos = None, 10 ** 9
    for cat, words in CATEGORY_KEYWORDS.items():
        for w in words:
            m = re.search(rf"\b{w}\b", cleaned)
            if m and m.start() < best_pos:
                best, best_pos = cat, m.start()
    return best


def extract_amount(text: str, allow_bare: bool) -> Optional[float]:
    def val(neg, num):
        v = round(float(num.replace(",", "")), 2)
        return -v if neg else v
    for rx in (CUR_PREFIX, CUR_SUFFIX):
        m = rx.search(text)
        if m:
            return val(m.group(1), m.group(2))
    nums = BARE_NUM.findall(text)
    if len(nums) == 1 and (allow_bare or nums[0][0]):   # a bare negative like "-20" is always an amount attempt
        return val(*nums[0])
    return None


def extract_receipt(text: str) -> Optional[bool]:
    if NO_RECEIPT.search(text):
        return False
    if HAS_RECEIPT.search(text):
        return True
    return None


def yes_no(norm: str) -> Optional[str]:
    t = re.sub(r"[.!?,]+$", "", norm.lower()).strip()
    toks = t.split()
    if t in YES or (toks and toks[0] in {"yes", "yeah", "yep", "yup", "y"} and len(toks) <= 3):
        return "yes"
    if t in NO or (toks and toks[0] in {"no", "nope", "nah"} and len(toks) <= 3):
        return "no"
    return None


POLICY_WORDS = [("policy", 3), ("limit", 3), ("allowed", 2), ("can i", 2), ("how much", 2), ("eligible", 2),
                ("reimbursable", 3), ("do i need", 2), ("cap", 1), ("maximum", 2), ("what is", 1), ("what's", 1),
                ("how long", 2), ("deadline", 2), ("covered", 2), ("is it ok", 2), ("need a receipt", 3),
                ("pre-approval", 2), ("preapproval", 2)]
CLAIM_WORDS = [("claim", 2), ("expense", 2), ("reimburse", 3), ("submit", 1), ("spent", 2), ("paid", 1),
               ("bought", 2), ("file", 1), ("need to", 1), ("want to", 1)]
STATUS_WORDS = [("status", 3), ("track", 2), ("where is", 2), ("update on", 2), ("progress", 2)]


def _score(text: str, table) -> int:
    low = text.lower()
    return sum(w for k, w in table if k in low)


def parse(text: str, today: dt.date, expecting: Optional[str] = None) -> NLUResult:
    """Parse one user turn. `expecting` is the slot the dialogue manager just asked about."""
    norm = normalize(text)
    e = Entities()
    e.claim_id = (CLAIM_ID.search(norm).group(0).upper() if CLAIM_ID.search(norm) else None)
    work = CLAIM_ID.sub(" ", norm)

    e.date, e.date_error, span = extract_date(work, today)
    if span:
        work = _blank(work, span)
    is_corr = bool(CORRECTION.search(norm))
    work_nodur = re.sub(r"\b\d+\s*(days?|nights?|km|hours?)\b", " ", work, flags=re.I)
    e.amount = extract_amount(work_nodur, allow_bare=(expecting == "amount" or is_corr))
    e.category = extract_category(norm)
    e.receipt = extract_receipt(norm)
    e.alcohol = bool(ALCOHOL.search(norm))
    e.yes_no = yes_no(norm)
    if expecting == "receipt" and e.receipt is None and e.amount is None and e.date is None:
        first = norm.lower().split()[0].strip(".,!") if norm else ""
        if first in {"yes", "yeah", "yep", "yup", "y", "sure"}:
            e.receipt, e.yes_no = True, "yes"
        elif first in {"no", "nope", "nah"}:
            e.receipt, e.yes_no = False, "no"

    scores = {"policy": _score(norm, POLICY_WORDS), "claim": _score(norm, CLAIM_WORDS),
              "status": _score(norm, STATUS_WORDS)}
    has_ent = e.any_claim_entity()

    if not norm:
        intent = "empty"
    elif CANCEL.search(norm) and not has_ent:
        intent = "cancel"
    elif e.claim_id or scores["status"] >= 2:
        intent = "check_status"
    elif has_ent and is_corr and not (scores["policy"] > scores["claim"] and "?" in norm):
        intent = "correction"
    elif scores["policy"] >= 2 and scores["policy"] >= scores["claim"] and ("?" in norm or not has_ent or scores["policy"] > 2):
        intent = "policy_question"
    elif scores["claim"] > 0 or has_ent:
        intent = "submit_claim" if scores["claim"] > 0 else "provide_info"
    elif e.yes_no == "yes":
        intent = "confirm"
    elif e.yes_no == "no":
        intent = "deny"
    elif GREETING.search(norm):
        intent = "greeting"
    elif HELP.search(norm):
        intent = "help"
    else:
        intent = "out_of_scope"
    return NLUResult(intent, e, norm, scores)
