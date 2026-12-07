# 16-minute Microsoft Stream video plan (all four speak, screen + voice)
| Time | Who | Content |
|---|---|---|
| 00:00-02:00 | All | Intro: problem, users, repo tree (`tree`), architecture diagram, `git tag`, startup `python -m app.cli --verbose` |
| 02:00-05:30 | M1 | Open `nlu.py`; explain `parse`, intent scoring; run `pytest tests/test_nlu.py -v`; run `python -m scripts.evaluate`; show challenge |
| 05:30-09:00 | M2 | `policy.json`, `search` (TF-IDF) and `evaluate`; live: "What is the hotel limit?", then UC5 flight; show challenge |
| 09:00-13:00 | M3 | `state.py` JSON file in `sessions/`; UC2 (missing info) and UC3 (correction) live; walk `_route`/`_apply`; challenge |
| 13:00-17:00 | M4 | `claims.py` SQLite (`sqlite3 claims.db "select * from claims"`), API via `/docs` swagger, UC7, edge cases, `pytest -v` full run; challenge |
| 17:00-18:00 | All | Limitations + Phase II plan. (Trim to land inside 12-20 min.) |
Checklist: test link permissions with another account; no secrets on screen; show all 5+ use cases; each person says their name and reg. no.
