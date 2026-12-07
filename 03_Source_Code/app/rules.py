"""MODULE 2b - Deterministic policy rules engine (validation + claim evaluation)."""
from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

PRIORITY = {"EXPIRED": 4, "NEEDS_APPROVAL": 3, "PENDING_DOCS": 2, "READY": 1}
STATUS_TEXT = {"READY": "Ready for processing", "NEEDS_APPROVAL": "Pending manager approval",
               "PENDING_DOCS": "On hold - missing receipt", "EXPIRED": "Rejected - outside submission window"}


@dataclass
class Evaluation:
    status: str
    eligible_amount: float
    issues: list = field(default_factory=list)   # [{"code","message","section"}]

    @property
    def submittable(self) -> bool:
        return self.status != "EXPIRED"

    @property
    def status_text(self) -> str:
        return STATUS_TEXT[self.status]


class PolicyRules:
    def __init__(self, policy_path: Path):
        d = json.loads(Path(policy_path).read_text())
        self.currency = d["currency"]
        self.window = d["claim_window_days"]
        self.threshold = d["receipt_threshold"]
        self.categories = d["categories"]

    def label(self, cat: str) -> str:
        return self.categories[cat]["label"]

    def receipt_required(self, cat: str, amount: Optional[float]) -> bool:
        rule = self.categories[cat]["receipt"]
        if rule == "always":
            return True
        return amount is not None and amount > self.threshold

    def evaluate(self, cat: str, amount: float, date: dt.date, receipt: Optional[bool],
                 today: dt.date, alcohol: bool = False) -> Evaluation:
        c = self.categories[cat]
        issues, eligible, statuses = [], amount, ["READY"]
        age = (today - date).days
        if age > self.window:
            issues.append({"code": "EXPIRED", "section": "1.1",
                           "message": f"The expense is {age} days old; claims must be filed within {self.window} days."})
            statuses.append("EXPIRED")
        if amount > c["limit"]:
            eligible = float(c["limit"])
            msg = (f"{amount:.2f} exceeds the {self.currency} {c['limit']} {c['unit']} limit; "
                   f"only {eligible:.2f} is eligible without approval.")
            if c.get("needs_preapproval_over_limit"):
                msg = f"Flights over {self.currency} {c['limit']} need manager pre-approval."
            issues.append({"code": "OVER_LIMIT", "section": c["section"], "message": msg})
            statuses.append("NEEDS_APPROVAL")
        if self.receipt_required(cat, amount) and receipt is not True:
            issues.append({"code": "MISSING_RECEIPT", "section": "1.2",
                           "message": "A receipt is required for this expense but none was provided; "
                                      "the claim will be held up to 14 days."})
            statuses.append("PENDING_DOCS")
        if alcohol:
            issues.append({"code": "ALCOHOL", "section": "2.1",
                           "message": "Alcohol is not reimbursable - make sure it is excluded from the amount."})
        status = max(statuses, key=lambda s: PRIORITY[s])
        return Evaluation(status, round(eligible, 2), issues)
