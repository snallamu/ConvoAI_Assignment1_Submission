"""MODULE 4b - Wires the components together (single place for dependency construction)."""
from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Optional

from . import config
from .claims import ClaimService
from .dialogue import DialogueManager
from .policy_retriever import PolicyRetriever
from .rules import PolicyRules
from .state import SessionStore


def build_manager(session_dir: Optional[Path] = None, db_path: Optional[Path] = None,
                  today: Optional[dt.date] = None) -> DialogueManager:
    policy = config.DATA_DIR / "policy.json"
    return DialogueManager(
        claims=ClaimService(db_path or config.CLAIMS_DB),
        retriever=PolicyRetriever(policy),
        store=SessionStore(session_dir or config.SESSION_DIR),
        rules=PolicyRules(policy),
        today=today)
