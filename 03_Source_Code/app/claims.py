"""MODULE 4a - Mock claim back-end (SQLite). Stands in for a real ERP/expense API."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from .config import DATA_DIR


class ClaimService:
    def __init__(self, db_path: Path, seed: bool = True):
        self.db = sqlite3.connect(str(db_path), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS claims(
            id TEXT PRIMARY KEY, employee TEXT, category TEXT, amount REAL, expense_date TEXT,
            receipt INTEGER, status TEXT, eligible_amount REAL, issues TEXT, created TEXT, note TEXT)""")
        if seed and self.db.execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 0:
            for c in json.loads((DATA_DIR / "seed_claims.json").read_text()):
                self._insert(c)

    def _insert(self, c: dict):
        self.db.execute("INSERT INTO claims VALUES(?,?,?,?,?,?,?,?,?,?,?)", (
            c["id"], c["employee"], c["category"], c["amount"], c["expense_date"],
            int(bool(c["receipt"])), c["status"], c["eligible_amount"],
            json.dumps(c["issues"]), c["created"], c.get("note", "")))
        self.db.commit()

    def _next_id(self) -> str:
        n = self.db.execute("SELECT MAX(CAST(SUBSTR(id,5) AS INTEGER)) FROM claims").fetchone()[0] or 1000
        return f"CLM-{n + 1}"

    def create(self, employee: str, category: str, amount: float, expense_date: str, receipt: Optional[bool],
               status_text: str, eligible: float, issue_codes: list, created: str, note: str = "") -> dict:
        rec = {"id": self._next_id(), "employee": employee, "category": category, "amount": amount,
               "expense_date": expense_date, "receipt": bool(receipt), "status": status_text,
               "eligible_amount": eligible, "issues": issue_codes, "created": created, "note": note}
        self._insert(rec)
        return rec

    def get(self, claim_id: str) -> Optional[dict]:
        r = self.db.execute("SELECT * FROM claims WHERE id=?", (claim_id.upper(),)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["issues"] = json.loads(d["issues"])
        return d
