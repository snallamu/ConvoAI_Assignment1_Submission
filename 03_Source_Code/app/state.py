"""MODULE 3a - Dialogue state and persistence (one JSON file per session)."""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

EMPTY_SLOTS = {"category": None, "amount": None, "date": None, "receipt": None}


@dataclass
class ConversationState:
    session_id: str
    stage: str = "idle"                 # idle | collecting | confirming | done
    slots: dict = field(default_factory=lambda: dict(EMPTY_SLOTS))
    flags: dict = field(default_factory=dict)       # e.g. {"alcohol": True}
    pending_slot: Optional[str] = None  # slot we just asked about
    last_category: Optional[str] = None # topic memory for follow-ups ("that")
    last_claim_id: Optional[str] = None
    retries: int = 0
    turn: int = 0
    history: list = field(default_factory=list)     # [{"role","text"}]

    def reset_claim(self):
        self.slots = dict(EMPTY_SLOTS)
        self.flags = {}
        self.pending_slot = None
        self.retries = 0

    def to_dict(self) -> dict:
        return asdict(self)


class SessionStore:
    def __init__(self, directory: Path):
        self.dir = Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, sid: str) -> Path:
        return self.dir / (re.sub(r"[^A-Za-z0-9_-]", "_", sid) + ".json")   # path-traversal safe

    def load(self, sid: str) -> ConversationState:
        p = self._path(sid)
        if p.exists():
            try:
                return ConversationState(**json.loads(p.read_text()))
            except (ValueError, TypeError):
                pass  # corrupted file -> start fresh
        return ConversationState(session_id=sid)

    def save(self, st: ConversationState):
        self._path(st.session_id).write_text(json.dumps(st.to_dict(), indent=2))

    def delete(self, sid: str):
        self._path(sid).unlink(missing_ok=True)
