"""Negative / edge-input tests (D4: at least two required)."""
import pytest


@pytest.mark.parametrize("msg,expected", [
    ("-20 for lunch", "greater than zero"),
    ("$0 lunch", "greater than zero"),
    ("$1,000,000 taxi", "maximum"),
    ("I spent $50 on lunch on 2027-01-10", "future"),
    ("my claim for 31 feb 2026 $20 lunch", "couldn't read the date"),
    ("status of CLM-9999", "couldn't find"),
    ("tell me a joke", "only help with expense"),
    ("   ", "Please type"),
])
def test_invalid_inputs_are_handled_gracefully(chat, msg, expected):
    assert expected in chat(msg)[0].text


def test_expired_claim_cannot_be_submitted(chat, dm):
    r = chat("lunch $30 on 2026-09-01", "yes", "yes")
    assert "Heads-up" in r[0].text
    assert "can't submit" in r[1].text.lower()
    assert dm.claims.get("CLM-1004") is None


def test_overlong_message_rejected(chat):
    assert "too long" in chat("a" * 600)[0].text


def test_repeated_misunderstanding_offers_cancel(chat):
    r = chat("claim a taxi", "blah", "huh", "zzz")
    assert "cancel" in r[3].text.lower()


def test_cancel_clears_slots(chat):
    r = chat("claim a taxi for $30", "cancel")
    assert r[1].slots["amount"] is None and r[1].stage == "idle"


def test_session_id_path_traversal_is_sanitised(dm, tmp_path):
    dm.handle("../../evil", "hello")
    assert not (tmp_path.parent / "evil.json").exists()


def test_alcohol_flagged(chat):
    r = chat("dinner $40 with wine yesterday and I have the receipt")
    assert "Alcohol is not reimbursable" in r[0].text
