import datetime as dt
import pytest
from app.factory import build_manager

TODAY = dt.date(2026, 12, 4)   # Friday; "yesterday" = 2026-12-03


@pytest.fixture
def dm(tmp_path):
    return build_manager(tmp_path / "sessions", tmp_path / "claims.db", TODAY)


@pytest.fixture
def chat(dm):
    def _chat(*messages, sid="t"):
        return [dm.handle(sid, m) for m in messages]
    return _chat
