"""MODULE 3b - Dialogue manager: slot filling, corrections, policy Q&A, confirmation, submission.

Turn pipeline:  normalize -> NLU -> route(intent, state) -> apply slots -> validate (rules)
                -> next question / summary / submit -> persist state -> reply
"""
from __future__ import annotations

import datetime as dt
import logging
import re
from dataclasses import dataclass, field
from typing import Optional

from . import config
from .claims import ClaimService
from .nlu import NLUResult, parse
from .policy_retriever import PolicyRetriever
from .rules import PolicyRules
from .state import ConversationState, SessionStore

log = logging.getLogger("expense_assistant")
SLOT_ORDER = ["category", "amount", "date", "receipt"]
CCY = "CAD"

HELP_TEXT = ("I'm the Expense Claim Assistant. I can:\n"
             "  - file an expense claim (e.g. \"I spent $42 on lunch yesterday\"),\n"
             "  - answer expense-policy questions (e.g. \"What is the hotel limit?\"),\n"
             "  - check a claim's status (e.g. \"status of CLM-1001\").\n"
             "Supported categories: meals, transport, lodging, flights, office supplies.")


@dataclass
class Reply:
    text: str
    intent: str
    stage: str
    slots: dict
    pending_slot: Optional[str]
    trace: dict = field(default_factory=dict)

    def to_dict(self):
        return self.__dict__


class DialogueManager:
    def __init__(self, claims: ClaimService, retriever: PolicyRetriever, store: SessionStore,
                 rules: PolicyRules, today: Optional[dt.date] = None, employee: str = "EMP-001"):
        self.claims, self.retriever, self.store, self.rules = claims, retriever, store, rules
        self._today, self.employee = today, employee

    @property
    def today(self) -> dt.date:
        return self._today or config.get_today()

    # ------------------------------------------------------------------ public
    def handle(self, session_id: str, message: str) -> Reply:
        st = self.store.load(session_id)
        st.turn += 1
        msg = (message or "")
        if len(msg) > config.MAX_MESSAGE_CHARS:
            text, nlu = (f"That message is too long (max {config.MAX_MESSAGE_CHARS} characters). "
                         "Please send a shorter one."), None
            intent = "invalid_input"
        else:
            nlu = parse(msg, self.today, expecting=st.pending_slot)
            intent = nlu.intent
            text = self._route(st, nlu)
        st.history += [{"role": "user", "text": msg}, {"role": "assistant", "text": text}]
        st.history = st.history[-40:]
        self.store.save(st)
        trace = {"turn": st.turn, "intent": intent,
                 "entities": {k: str(v) for k, v in vars(nlu.entities).items() if v not in (None, False)} if nlu else {}}
        log.info("session=%s %s", session_id, trace)
        return Reply(text, intent, st.stage, dict(st.slots), st.pending_slot, trace)

    def reset(self, session_id: str):
        self.store.delete(session_id)

    # ----------------------------------------------------------------- routing
    def _route(self, st: ConversationState, nlu: NLUResult) -> str:
        e, intent = nlu.entities, nlu.intent
        if intent == "empty":
            return "Please type a message - for example \"I want to claim a taxi\". Type \"help\" for options."
        if intent == "cancel":
            st.reset_claim(); st.stage = "idle"
            return "Okay, I've cancelled the current claim. Nothing was submitted."
        if intent in ("greeting", "help"):
            return HELP_TEXT + self._resume_hint(st)
        if intent == "check_status":
            return self._status(st, e.claim_id) + self._resume_hint(st)
        if intent == "policy_question":
            return self._policy(st, nlu) + self._resume_hint(st)

        if intent == "confirm":
            if st.stage == "confirming":
                return self._submit(st)
            return "There's nothing to confirm yet. " + (self._resume_hint(st).strip() or "Tell me what you'd like to claim.")
        if intent == "deny":
            if st.stage == "confirming":
                st.stage, st.pending_slot = "collecting", None
                return "No problem - nothing was submitted. What would you like to change (category, amount, date or receipt)?"
            return "Okay. " + (self._resume_hint(st).strip() or "Let me know if you'd like to file a claim.")

        if intent in ("submit_claim", "provide_info", "correction"):
            if st.stage in ("idle", "done"):
                st.reset_claim(); st.stage = "collecting"
            changes, errors = self._apply(st, nlu)
            prefix = ""
            if errors:
                prefix = " ".join(errors) + "\n"
            elif [c for c in changes if c[1] is not None]:
                prefix = "Updated " + "; ".join(f"{s}: {self._fmt(s, o)} -> {self._fmt(s, n)}"
                                                 for s, o, n in changes if o is not None) + ".\n"
            if any(c[0] == "date" for c in changes):
                age = (self.today - dt.date.fromisoformat(st.slots["date"])).days
                if age > self.rules.window:
                    prefix += (f"Heads-up: {st.slots['date']} is {age} days ago, outside the "
                               f"{self.rules.window}-day submission window (Policy 1.1).\n")
            if st.stage == "confirming" and e.yes_no == "yes" and not changes and not errors:
                return self._submit(st)
            if changes or not errors:
                st.retries = 0
            else:
                st.retries += 1
            if st.stage == "confirming" and not errors:
                st.pending_slot = "confirm"
            return prefix + self._advance(st, after_errors=bool(errors))

        # out_of_scope
        if st.stage in ("collecting", "confirming") and st.pending_slot:
            st.retries += 1
            if st.retries >= config.MAX_RETRIES:
                st.retries = 0
                return ("I'm having trouble understanding. Type \"cancel\" to stop this claim, "
                        "or \"help\" to see what I can do.\n" + self._question(st))
            return "Sorry, I didn't catch that. " + self._question(st)
        return ("I can only help with expense claims, policy questions and claim status. "
                "Type \"help\" to see examples.")

    # --------------------------------------------------------------- slot logic
    def _apply(self, st: ConversationState, nlu: NLUResult):
        e, s = nlu.entities, st.slots
        changes, errors = [], []
        if e.category and e.category != s["category"]:
            changes.append(("category", s["category"], e.category)); s["category"] = e.category
        if e.category:
            st.last_category = e.category
        if e.amount is not None:
            if e.amount <= 0:
                errors.append("The amount must be greater than zero.")
            elif e.amount > config.MAX_AMOUNT:
                errors.append(f"{CCY} {e.amount:,.2f} is above the {CCY} {config.MAX_AMOUNT:,.0f} maximum I can process; "
                              "please check the amount.")
            elif e.amount != s["amount"]:
                changes.append(("amount", s["amount"], e.amount)); s["amount"] = e.amount
        if e.date_error:
            errors.append(f"I couldn't read the date \"{e.date_error}\". Please use a format like 2026-12-01 or \"yesterday\".")
        elif e.date:
            if e.date > self.today:
                errors.append(f"{e.date.isoformat()} is in the future - the expense date can't be later than today ({self.today.isoformat()}).")
            elif e.date.isoformat() != s["date"]:
                changes.append(("date", s["date"], e.date.isoformat())); s["date"] = e.date.isoformat()
        if e.receipt is not None and e.receipt != s["receipt"]:
            changes.append(("receipt", s["receipt"], e.receipt)); s["receipt"] = e.receipt
        if e.alcohol:
            st.flags["alcohol"] = True
        return changes, errors

    def _missing(self, st: ConversationState) -> Optional[str]:
        s = st.slots
        for slot in SLOT_ORDER:
            if slot == "receipt":
                if s["category"] and s["amount"] is not None and self.rules.receipt_required(s["category"], s["amount"]) \
                        and s["receipt"] is None:
                    return "receipt"
                continue
            if s[slot] is None:
                return slot
        return None

    def _advance(self, st: ConversationState, after_errors: bool = False) -> str:
        missing = self._missing(st)
        if missing:
            st.stage, st.pending_slot = "collecting", missing
            return self._question(st)
        st.stage, st.pending_slot = "confirming", "confirm"
        return self._summary(st)

    def _question(self, st: ConversationState) -> str:
        slot, s = st.pending_slot, st.slots
        if slot == "category":
            return "What type of expense is it? (meals, transport, lodging, flights or office supplies)"
        if slot == "amount":
            return "How much was it (in CAD)?"
        if slot == "date":
            return "What was the expense date? (e.g. 2026-12-01, \"yesterday\", \"3 days ago\")"
        if slot == "receipt":
            return f"A receipt is required for this {self.rules.label(s['category']).lower()} expense. Do you have it? (yes/no)"
        if slot == "confirm":
            return "Submit this claim? Say \"yes\" to submit, or tell me what to change."
        return ""

    def _resume_hint(self, st: ConversationState) -> str:
        if st.stage in ("collecting", "confirming") and st.pending_slot:
            return "\n\nBack to your claim: " + self._question(st)
        return ""

    def _fmt(self, slot: str, v):
        if v is None: return "none"
        if slot == "amount": return f"{CCY} {v:.2f}"
        if slot == "receipt": return "provided" if v else "not provided"
        if slot == "category": return self.rules.label(v)
        return str(v)

    # ------------------------------------------------------------ evaluate/summary
    def _evaluate(self, st: ConversationState):
        s = st.slots
        return self.rules.evaluate(s["category"], s["amount"], dt.date.fromisoformat(s["date"]),
                                   s["receipt"], self.today, st.flags.get("alcohol", False))

    def _summary(self, st: ConversationState) -> str:
        s, ev = st.slots, self._evaluate(st)
        rec = ("Provided" if s["receipt"] else "Not provided") if self.rules.receipt_required(s["category"], s["amount"]) \
            else ("Provided" if s["receipt"] else "Not required")
        lines = ["Here's your claim summary:",
                 f"  Category : {self.rules.label(s['category'])}",
                 f"  Amount   : {CCY} {s['amount']:.2f}",
                 f"  Date     : {s['date']}",
                 f"  Receipt  : {rec}",
                 f"  Policy   : {ev.status_text}"]
        for i in ev.issues:
            lines.append(f"  - {i['message']} (Policy {i['section']})")
        if ev.status == "EXPIRED":
            return "\n".join(lines) + "\nI can't submit this one. If the date is wrong, tell me the correct date; otherwise say \"cancel\"."
        if ev.eligible_amount != s["amount"]:
            lines.append(f"  Eligible without approval: {CCY} {ev.eligible_amount:.2f}")
        return "\n".join(lines) + "\nSubmit this claim? Say \"yes\" to submit, or tell me what to change (e.g. \"actually it was $45\")."

    def _submit(self, st: ConversationState) -> str:
        ev = self._evaluate(st)
        if not ev.submittable:
            return "I can't submit this claim because it is outside the submission window. Please correct the date or say \"cancel\"."
        s = st.slots
        note = {"READY": "Payment within 10 business days after processing.",
                "NEEDS_APPROVAL": "Your manager will be notified to approve the amount above the limit.",
                "PENDING_DOCS": "Upload the receipt within 14 days or the claim will be rejected."}[ev.status]
        rec = self.claims.create(self.employee, s["category"], s["amount"], s["date"], s["receipt"],
                                 ev.status_text, ev.eligible_amount, [i["code"] for i in ev.issues],
                                 self.today.isoformat(), note)
        st.last_claim_id, st.stage = rec["id"], "done"
        st.reset_claim()
        return (f"Claim submitted! Reference: {rec['id']}\n  Status: {rec['status']}\n  Next step: {note}\n"
                f"You can ask me \"status of {rec['id']}\" any time.")

    # ------------------------------------------------------------ policy & status
    def _policy(self, st: ConversationState, nlu: NLUResult) -> str:
        # Context hint: explicit category > pronoun reference ("that/it") > claim in progress. Otherwise none,
        # so an unrelated question ("how long until I get paid?") is not biased by an earlier topic.
        refers_back = re.search(r"\b(that|it|this|those|there)\b", nlu.text, re.I)
        hint = nlu.entities.category or ((st.slots.get("category") or st.last_category) if refers_back else None) \
            or (st.slots.get("category") if st.stage in ("collecting", "confirming") else None)
        if nlu.entities.category:
            st.last_category = nlu.entities.category
        hits = self.retriever.search(nlu.text, category_hint=hint)
        if not hits:
            return ("I couldn't find that in the expense policy. I can answer questions about meals, transport, "
                    "lodging, flights, office supplies, receipts, deadlines and payment.")
        out = []
        for sec, _ in hits:
            out.append(f"{sec['text']} [Policy {sec['id']} - {sec['title']}]")
            if sec.get("category") and not nlu.entities.category:
                st.last_category = sec["category"]
        return "\n".join(out)

    def _status(self, st: ConversationState, claim_id: Optional[str]) -> str:
        cid = claim_id or st.last_claim_id
        if not cid:
            return "Which claim? Please give the reference, e.g. \"status of CLM-1001\"."
        rec = self.claims.get(cid)
        if not rec:
            return f"I couldn't find a claim with reference {cid}. Please check the number."
        st.last_claim_id = rec["id"]
        return (f"{rec['id']}: {self.rules.label(rec['category'])}, {CCY} {rec['amount']:.2f} "
                f"(expense date {rec['expense_date']}).\n  Status: {rec['status']}\n  Note: {rec['note']}")
