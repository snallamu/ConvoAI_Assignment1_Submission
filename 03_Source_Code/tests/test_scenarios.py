"""Functional scenario tests (D4). Each test = one use case from docs/USE_CASES in the report."""


def test_uc1_complete_claim_carries_context(chat, dm):
    r = chat("I spent $42 on lunch yesterday", "yes", "yes")
    assert "receipt" in r[0].text.lower() and r[0].pending_slot == "receipt"   # category/amount/date remembered
    assert r[1].stage == "confirming" and "2026-12-03" in r[1].text
    assert "CLM-1004" in r[2].text
    assert dm.claims.get("CLM-1004")["status"] == "Ready for processing"


def test_uc2_missing_info_asked_slot_by_slot(chat):
    r = chat("I want to claim a taxi", "$35", "2026-12-01", "no receipt", "yes")
    assert [x.pending_slot for x in r[:4]] == ["amount", "date", "receipt", "confirm"]
    assert "On hold - missing receipt" in r[4].text


def test_uc3_user_correction_updates_and_reevaluates(chat, dm):
    r = chat("I had dinner for $58 on 2026-12-02 and I have the receipt", "actually it was 45", "yes")
    assert "Pending manager approval" in r[0].text
    assert "Updated amount" in r[1].text and "Ready for processing" in r[1].text
    assert dm.claims.get("CLM-1004")["amount"] == 45.0


def test_uc3b_correction_of_category(chat):
    r = chat("claim a taxi for $60 yesterday", "actually it was a hotel not a taxi")
    assert "Updated category" in r[1].text and "Lodging" in r[1].text


def test_uc4_policy_answer_is_cited_and_context_followup(chat):
    r = chat("What is the hotel limit?", "and do I need a receipt for that?")
    assert "250" in r[0].text and "[Policy 2.3" in r[0].text
    assert "receipt" in r[1].text.lower() and "[Policy" in r[1].text


def test_uc5_overlimit_flight_needs_approval(chat, dm):
    r = chat("I bought a flight for $950 on 2026-11-20, I have the receipt", "yes")
    assert "pre-approval" in r[0].text and r[0].stage == "confirming"
    assert dm.claims.get("CLM-1004")["status"] == "Pending manager approval"


def test_uc6_policy_interruption_then_resume(chat):
    r = chat("claim a taxi ride", "what's the limit for that?", "$80")
    assert "100" in r[1].text and "Back to your claim" in r[1].text
    assert r[2].pending_slot == "date"          # slots survived the interruption


def test_uc7_status_lookup(chat):
    r = chat("status of CLM-1002")
    assert "Pending manager approval" in r[0].text


def test_state_persists_across_manager_instances(tmp_path):
    from tests.conftest import TODAY
    from app.factory import build_manager
    a = build_manager(tmp_path / "s", tmp_path / "c.db", TODAY)
    a.handle("p", "I spent $20 on coffee")
    b = build_manager(tmp_path / "s", tmp_path / "c.db", TODAY)   # simulated restart
    r = b.handle("p", "yesterday")
    assert r.stage == "confirming" and r.slots["amount"] == 20.0 and "Coffee" not in r.text
