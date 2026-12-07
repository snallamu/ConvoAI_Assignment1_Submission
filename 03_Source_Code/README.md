# Expense Claim Assistant (Conversational AI - Assignment 1, Phase I)

Task-oriented assistant (Appendix A, project **#21 Expense claim assistant**) that collects claim details over
several turns, applies a sample expense policy, flags missing documentation, answers policy questions with
citations, and files a mock claim. Synthetic data only; no real credentials or PII.

## Setup (Python 3.10+; tested on 3.12)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # optional; defaults work
```
## Run
```bash
python -m app.cli --verbose                 # terminal chat (shows NLU trace)
uvicorn app.api:app --reload                # Vue web UI at http://127.0.0.1:8000/  (Swagger at /docs)
curl -X POST localhost:8000/chat -H 'Content-Type: application/json' \
     -d '{"session_id":"s1","message":"I spent $42 on lunch yesterday"}'
```
## Test / evaluate / regenerate evidence
```bash
python -m pytest -v                         # 28 tests (scenario, edge, NLU, API)
python -m scripts.evaluate                  # intent/slot accuracy, task completion -> docs/metrics.json
python -m scripts.run_transcripts           # conversation transcripts -> docs/transcripts.md
EXPENSE_TODAY=2026-12-04 python -m app.cli  # pin "today" for reproducible dates
```
## Layout and ownership
| Module | Files | Owner |
|---|---|---|
| M1 NLU: preprocessing, intent, entities; NLU evaluation | `app/nlu.py`, `scripts/evaluate.py`, `data/eval_set.json`, `tests/test_nlu.py` | Bharat M (2025aa05641) |
| M2 Policy knowledge: retrieval + rules engine | `app/policy_retriever.py`, `app/rules.py`, `data/policy.json` | Rajeshkumar Pudi (2025aa05763) |
| M3 Dialogue: state, slot filling, corrections, orchestration | `app/state.py`, `app/dialogue.py`, `tests/test_scenarios.py` | Saravanan Nallamuthu (2025ab05285) |
| M4 Integration: back-end, API, CLI, config, tests/CI, transcripts | `app/static/*` (Vue 3 UI), `app/claims.py`, `app/factory.py`, `app/api.py`, `app/cli.py`, `app/config.py`, `tests/test_edge_cases.py`, `tests/test_api.py`, `scripts/run_transcripts.py` | Sweta Gaur (2025aa05644) |

Phase I snapshot is tagged `assignment-1`:  `git tag assignment-1 && git push origin assignment-1`.
Architecture, report outline, contribution matrix and video plan are in the numbered folders of the submission package (`../02_*` ... `../08_*`). `docs/` here only receives script output.

## Web UI (Vue 3)
`app/static/` holds a no-build Vue 3 single-page app (`index.html`, `app.js`, `style.css`); Vue itself is bundled in
`static/vendor/` so it works offline in the lab. It calls `POST /chat` and shows quick-reply chips plus a live panel with
dialogue stage, pending slot, filled slots and last-turn NLU entities. On a remote lab host use
`uvicorn app.api:app --host 0.0.0.0 --port 8000` and open `http://<host>:8000/` (or SSH-tunnel: `ssh -L 8000:localhost:8000 <host>`).

## Design documents
(in `../02_Architecture_and_Design/`) `Design_Document_Expense_Claim_Assistant.pdf` (design document incl. class, component and state diagrams);
sources in `docs/diagrams/` (`gen_dot.py` -> `.dot` -> PNG/SVG via graphviz `dot`).
Regenerate: `python docs/diagrams/gen_dot.py` (inside docs/diagrams), `dot -Tpng class_diagram.dot -o class_diagram.png`, then `python scripts/build_design_doc.py` (needs reportlab, pillow).
