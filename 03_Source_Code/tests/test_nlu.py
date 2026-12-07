import datetime as dt
from app.nlu import parse

T = dt.date(2026, 12, 4)


def test_dates():
    assert parse("yesterday", T).entities.date == dt.date(2026, 12, 3)
    assert parse("3 days ago", T).entities.date == dt.date(2026, 12, 1)
    assert parse("last monday", T).entities.date == dt.date(2026, 11, 30)
    assert parse("on 2 Dec", T).entities.date == dt.date(2026, 12, 2)
    assert parse("Nov 20, 2026", T).entities.date == dt.date(2026, 11, 20)


def test_amount_formats():
    assert parse("it was $1,250.50", T).entities.amount == 1250.5
    assert parse("45 dollars", T).entities.amount == 45
    assert parse("45", T).entities.amount is None            # bare number ignored unless expected
    assert parse("45", T, expecting="amount").entities.amount == 45


def test_intents():
    assert parse("What is the meal limit?", T).intent == "policy_question"
    assert parse("I spent $20 on coffee", T).intent == "submit_claim"
    assert parse("actually make it 30", T).intent == "correction"
    assert parse("status of clm-1001", T).entities.claim_id == "CLM-1001"
