"""Central configuration. Environment variables override defaults (see .env.example)."""
import datetime as dt
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SESSION_DIR = Path(os.getenv("SESSION_DIR", BASE_DIR / "sessions"))
CLAIMS_DB = Path(os.getenv("CLAIMS_DB", BASE_DIR / "claims.db"))
MAX_AMOUNT = 10_000.0       # sanity ceiling for a single claim (CAD)
MAX_MESSAGE_CHARS = 500     # input-length guard
MAX_RETRIES = 3             # consecutive misunderstood turns before we offer to reset


def get_today() -> dt.date:
    """Today's date; EXPENSE_TODAY pins it so experiments are reproducible."""
    v = os.getenv("EXPENSE_TODAY")
    return dt.date.fromisoformat(v) if v else dt.date.today()
