# Contribution matrix

Course S1-26_AIMLCZG521 - Conversational AI, Assignment 1 (Expense Claim Assistant)

| Member | Reg. No. | Module / feature | Files / functions | Commit / PR links | Video mm:ss | Challenge -> resolution |
|---|---|---|---|---|---|---|
| Bharat M | 2025aa05641 | M1 NLU + evaluation | `nlu.py: parse, extract_date, extract_amount`; `scripts/evaluate.py`; `data/eval_set.json`; `tests/test_nlu.py` | [add link] | 02:00-05:30 | Bare numbers ("45") ambiguous with dates/IDs -> blank date and claim-ID spans before amount extraction; accept bare numbers only when `expecting=="amount"` or a correction marker is present |
| Rajeshkumar Pudi | 2025aa05763 | M2 Policy retrieval + rules | `policy_retriever.py: search`; `rules.py: evaluate`; `data/policy.json` | [add link] | 05:30-09:00 | Follow-up "limit for that?" retrieved a generic section -> category hint boost (+0.30) |
| Saravanan Nallamuthu | 2025ab05285 | M3 State + dialogue manager | `dialogue.py: _route, _apply, _advance`; `state.py`; `tests/test_scenarios.py` | [add link] | 09:00-13:00 | Corrections vs first fill -> store (slot, old, new) change tuples; "yes" after a no-op change submits |
| Sweta Gaur | 2025aa05644 | M4 Integration: back-end, API, CLI, UI, tests, transcripts | `claims.py`, `api.py`, `cli.py`, `config.py`, `factory.py`, `static/*`, `tests/test_edge_cases.py`, `tests/test_api.py`, `scripts/run_transcripts.py` | [add link] | 13:00-17:00 | Reproducible dates and isolated DBs in tests -> `EXPENSE_TODAY` + tmp_path fixtures |

Each row must match real commits and what the member says in the video. Fill the commit/PR links from the member's own commits.
