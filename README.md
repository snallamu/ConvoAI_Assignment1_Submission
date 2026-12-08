# Expense Claim Assistant - Conversational AI Assignment 1 (Phase I)

| | |
|---|---|
| **Course** | S1-26_AIMLCZG521 - Conversational AI, BITS Pilani WILP (M.Tech AI & ML) |
| **Project** | Appendix A, #21 - Expense claim assistant |
| **Repository** | https://github.com/snallamu/ConvoAI_Assignment1 |
| **Video (Stream)** | _paste URL after upload_ |
| **Pinned date for reproducibility** | `EXPENSE_TODAY=2026-12-04` |

## 1. Team

| # | Member | Reg. No. | Email | Module |
|---|---|---|---|---|
| 1 | Bharat M | 2025aa05641 | 2025aa05641@wilp.bits-pilani.ac.in | M1 NLU |
| 2 | Rajeshkumar Pudi | 2025aa05763 | 2025aa05763@wilp.bits-pilani.ac.in | M2 Policy knowledge |
| 3 | Saravanan Nallamuthu | 2025ab05285 | 2025ab05285@wilp.bits-pilani.ac.in | M3 Dialogue management |
| 4 | Sweta Gaur | 2025aa05644 | 2025aa05644@wilp.bits-pilani.ac.in | M4 Integration |

## 2. Abstract

Employees often abandon or mis-file expense claims because the policy rules (limits, receipt rules, the 30-day window) are hard to find and the forms are tedious. Finance teams then reject or chase incomplete claims. This project is a task-oriented conversational assistant that collects claim details over several turns, asks only for what is missing, applies a sample expense policy deterministically, flags missing documentation, answers policy questions with section citations, accepts corrections mid-conversation, and files a mock claim into a SQLite back-end. It is rule-based (no LLM, no GPU, no external services) so that every decision is explainable and testable. It is exposed through a CLI, a FastAPI REST endpoint and a Vue 3 chat UI. All data is synthetic.

## 3. Problem definition

- **Domain:** finance / corporate expense management.
- **Target users:** employees filing business-expense claims.
- **Boundaries:** mock policy, synthetic claims, five categories, CAD only, one expense per claim, no real payments.

### Objectives
| ID | Objective | Result (dev set) |
|---|---|---|
| O1 | Intent accuracy >= 90% on the labelled set | 100% (n=31) |
| O2 | Slot accuracy >= 90% | 100% (n=24) |
| O3 | Task completion >= 90% on scripted flows | 100% |
| O4 | 100% of over-limit, missing-receipt and expired claims flagged | Covered by tests |
| O5 | Every policy answer carries a citation | Covered by UC4 test |
| O6 | <= 6 turns for a standard claim | 3.0 average |

### Functional requirements
FR1 multi-turn slot filling; FR2 ask for missing fields; FR3 apply corrections and re-evaluate; FR4 policy Q&A with citation; FR5 flag missing documentation; FR6 submit and return a reference; FR7 status lookup; FR8 validate and handle invalid input.

## 4. Sample policy (data/policy.json)

| Category | Limit (CAD) | Unit | Receipt | Section |
|---|---|---|---|---|
| Meals | 50 | per meal | Over CAD 25 | 2.1 |
| Ground transport | 100 | per trip | Always | 2.2 |
| Lodging | 250 | per night | Always | 2.3 |
| Flights | 800 | per ticket | Always; pre-approval if over limit | 2.4 |
| Office supplies | 200 | per claim | Always | 2.5 |

General rules: claims must be submitted within 30 days of the expense date (1.1); receipts are required over CAD 25 and always for transport, lodging, flights and supplies, and a claim with a missing receipt is held for up to 14 days (1.2); alcohol is not reimbursable.

## 5. Use cases

| # | Scenario | Example input | Expected behaviour | Success criterion |
|---|---|---|---|---|
| UC1 | Complete claim, context carried | "I spent $42 on lunch yesterday" -> "yes" -> "yes" | Extracts category, amount, date; asks receipt; summarises; submits | Claim ID returned; status Ready; <= 3 turns |
| UC2 | Missing information | "I want to claim a taxi" -> "$35" -> "2026-12-01" -> "no receipt" | Asks amount, date, receipt in order; flags missing receipt | Each question asked once; status On hold - missing receipt |
| UC3 | User correction | "dinner $58 ..." -> "actually it was 45" | Reports old -> new value and re-applies policy | Status flips Pending approval -> Ready; stored amount 45 |
| UC4 | Policy Q&A + follow-up | "What is the hotel limit?" -> "do I need a receipt for that?" | Cited answers; "that" resolved to lodging | Contains CAD 250 and [Policy 2.3]; follow-up cites a receipt rule |
| UC5 | Over-limit routing | "flight $950 on 2026-11-20, I have the receipt" | All slots in one turn; pre-approval flag | Status Pending manager approval |
| UC6 | Interruption and resume | "claim a taxi" -> "what's the limit for that?" -> "$80" | Answers, then resumes the pending question; slots preserved | Limit 100 shown; next pending slot = date |
| UC7 | Status lookup | "status of CLM-1002" | Returns status and note from back-end | Matches seeded record |

## 6. Architecture

```mermaid
flowchart LR
  U[User] -->|text| UI[Vue 3 chat UI<br/>static/app.js]
  UI -->|POST /chat| I[CLI / REST API<br/>cli.py, api.py]
  U -->|terminal| I
  I --> DM[Dialogue Manager<br/>dialogue.py]
  DM --> NLU[NLU<br/>nlu.py]
  NLU -->|intent + entities| DM
  DM <--> ST[(Session store - JSON<br/>state.py)]
  DM --> RET[Policy retriever TF-IDF<br/>policy_retriever.py]
  RET --> POL[(policy.json)]
  DM --> RUL[Rules engine<br/>rules.py]
  RUL --> POL
  DM --> CS[Claim service - SQLite<br/>claims.py]
  DM -->|templated response| I
```

### One-turn pipeline
1. **Input guard** - empty or over 500 characters rejected.
2. **Preprocess** - unicode quotes, whitespace.
3. **NLU** - dates, amounts, category, receipt, claim ID, yes/no; weighted keyword intent scoring. The slot the bot just asked about (`pending_slot`) is passed in so bare answers like "45" are read correctly.
4. **Route by intent** - cancel, help, status, policy, confirm, deny, claim flow.
5. **Slot update** - validate (amount > 0 and <= 10,000; date not in the future) and record changes as (slot, old, new) tuples, which is how corrections are detected.
6. **Next action** - missing slot -> ask; all filled -> rules engine -> summary -> confirm -> submit via claim service.
7. **Persist and respond** - JSON state per session, templated reply, trace logged.

### Dialogue state
`ConversationState`: `stage` (idle | collecting | confirming | done), `slots{category, amount, date, receipt}`, `pending_slot`, `flags{alcohol}`, `last_category` (topic memory for "that"), `last_claim_id`, `retries`, `history[-40:]`. Context is carried by persisted slots, `pending_slot` for elliptical answers, and `last_category` for policy follow-ups.

### Module interfaces
| Module | Interface |
|---|---|
| nlu | `parse(text, today, expecting) -> NLUResult(intent, Entities)` |
| policy_retriever | `PolicyRetriever.search(query, category_hint, k) -> [(section, score)]` |
| rules | `PolicyRules.evaluate(cat, amount, date, receipt, today, alcohol) -> Evaluation(status, eligible_amount, issues)` |
| state | `SessionStore.load/save/delete(session_id)` |
| claims | `ClaimService.create(...) -> dict`, `.get(claim_id)` |
| dialogue | `DialogueManager.handle(session_id, message) -> Reply` |

### Design choices and trade-offs
| Decision | Choice | Why | Trade-off |
|---|---|---|---|
| Intent / entities | Rule-based + regex | Deterministic, offline, explainable, easy to unit test | Brittle on unseen phrasing -> Phase II embedding/LLM fallback |
| Policy Q&A | Hand-written TF-IDF + section citations | Small policy; citations mandatory; no vector DB needed | No semantic matching of paraphrases |
| Compliance decisions | Deterministic rules engine | Financial rules must be exact and auditable | Rules maintained by hand |
| State | JSON file per session | Simple, inspectable, survives restarts | Not concurrency-safe |
| Back-end | SQLite mock claim service | Realistic persistence, zero setup | Single node |
| Interface | Vue 3 SPA (no build) + FastAPI + CLI | Live state panel shows context carry-over; works offline in the lab | No auth, single user |
| Responses | Templates | Predictable, no hallucination | Less fluent |

## 7. Module split and ownership

| Module | Owner | Files | Report sections | Video slot |
|---|---|---|---|---|
| **M1 NLU** - preprocessing, intent, entities, NLU evaluation | Bharat M | `app/nlu.py`, `scripts/evaluate.py`, `data/eval_set.json`, `tests/test_nlu.py` | 7 (NLU), 9 (metrics) | 02:00-05:30 |
| **M2 Policy knowledge** - retrieval and rules engine | Rajeshkumar Pudi | `app/policy_retriever.py`, `app/rules.py`, `data/policy.json` | 6 (trade-offs), 7 (policy) | 05:30-09:00 |
| **M3 Dialogue** - state, slot filling, corrections, orchestration | Saravanan Nallamuthu | `app/state.py`, `app/dialogue.py`, `tests/test_scenarios.py` | 5 (state, pipeline), 7 (dialogue), 8 (transcripts) | 09:00-13:00 |
| **M4 Integration** - back-end, API, CLI, UI, config, tests, transcripts | Sweta Gaur | `app/claims.py`, `app/api.py`, `app/cli.py`, `app/config.py`, `app/factory.py`, `app/static/*`, `tests/test_edge_cases.py`, `tests/test_api.py`, `scripts/run_transcripts.py` | 7 (integration), 10 (test table), 11 (limitations), reproducibility block | 13:00-17:00 |
| **Shared** | All four | Use cases, architecture, report sections 1-4 and 12-15 | 1-4, 12-15 | 00:00-02:00, 17:00-18:00 |

### Contribution matrix
| Member | Reg. No. | Challenge -> resolution | Commit / PR links |
|---|---|---|---|
| Bharat M | 2025aa05641 | Bare numbers ("45") ambiguous with dates/IDs -> blank date and claim-ID spans before amount extraction; accept bare numbers only when `expecting=="amount"` or a correction marker is present | _add_ |
| Rajeshkumar Pudi | 2025aa05763 | Follow-up "limit for that?" retrieved a generic section -> category hint boost (+0.30) | _add_ |
| Saravanan Nallamuthu | 2025ab05285 | Corrections vs first fill -> store (slot, old, new) tuples; "yes" after a no-op change submits | _add_ |
| Sweta Gaur | 2025aa05644 | Reproducible dates and isolated DBs in tests -> `EXPENSE_TODAY` + `tmp_path` fixtures | _add_ |

## 8. Repository layout

```
ConvoAI_Assignment1/
├── ASSIGNMENT_README.md            <- this file
├── 01_Problem_and_Use_Cases/       USE_CASES.md, Problem_and_Use_Cases.pdf
├── 02_Architecture_and_Design/     ARCHITECTURE.md, design-document PDF, Flowcharts PDF/PNG, Source_Code_Walkthrough (md + pdf), diagrams/
├── 03_Source_Code/                 app/, data/, scripts/, tests/, requirements.txt, setup scripts
├── 04_Testing_and_Evaluation/      metrics.json, evidence/
├── 05_Conversation_Transcripts/    transcripts.md, Conversation_Transcripts.pdf
├── 06_Technical_Report/            Technical_Report.pdf, REPORT_OUTLINE.md
├── 07_Contribution_Matrix/         CONTRIBUTION_MATRIX.md, Contribution_Matrix.pdf, COMMIT_PLAN.md
└── 08_Video_Plan_and_Links/        VIDEO_SCRIPT.md, VIDEO_LINK.md   (the video file itself is not stored)
```

## 9. Setup and run

```bash
cd 03_Source_Code
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # optional; defaults work

python -m app.cli --verbose                            # terminal chat with NLU trace
uvicorn app.api:app --reload                           # web UI at http://127.0.0.1:8000/ (Swagger at /docs)
curl -X POST localhost:8000/chat -H 'Content-Type: application/json' \
     -d '{"session_id":"s1","message":"I spent $42 on lunch yesterday"}'
```

## 10. Testing and evaluation

```bash
EXPENSE_TODAY=2026-12-04 python -m pytest -v                  # 28 tests
EXPENSE_TODAY=2026-12-04 python -m scripts.evaluate           # writes docs/metrics.json
EXPENSE_TODAY=2026-12-04 python -m scripts.run_transcripts    # writes docs/transcripts.md
```

| Metric | Definition | Value |
|---|---|---|
| Intent accuracy | correct intents / labelled utterances | 1.0 (31) |
| Slot accuracy | correct slot values / labelled slots | 1.0 (24) |
| Task completion rate | scripted flows reaching a submitted claim / flows | 1.0 |
| Avg. turns to completion | mean turns per completed flow | 3.0 |

Validated: 28 passed in the submission layout. The test files cover scenarios UC1-UC7, edge cases (invalid input, expired claims, over-long messages, repeated misunderstanding, cancel, session-ID path traversal, alcohol flag), NLU (dates, amounts, intents) and the API (round trip, UI served).

**Caveat:** the eval set was written by the team, so these figures are a development-set result and are optimistic. Do not present them as generalisation performance.

### Test table (complete in the report with screenshots)
Required: at least 7 tests, at least 2 negative. Columns: ID | scenario | input | expected | actual | pass/fail | screenshot. Negative candidates already in the suite: expired claim cannot be submitted, invalid inputs handled gracefully, over-long message rejected, path-traversal session ID sanitised.

## 11. Reproducibility block (mandatory in report)

| Item | Value | Status |
|---|---|---|
| Python | 3.12.x per template | **Mismatch:** `evidence/environment.txt` shows Python 3.14.3. Re-run on 3.12 in Prayogshala, or report 3.14.3 honestly |
| pytest | 8.x | `requirements.txt` says `pytest>=7.4`; record the actual version |
| fastapi / uvicorn | 0.115.0 / 0.30.6 | Pinned |
| Model | none (rule-based; no quantisation, no GPU) | n/a |
| Test workload | `tests/` + `data/eval_set.json` | n/a |
| Pinned date | `EXPENSE_TODAY=2026-12-04` | n/a |
| Latency | mean and p95 over 100 repeated `handle()` calls | **Not yet measured** |

## 12. Limitations (state honestly)
Rule-based NLU fails on paraphrases it was not written for; evaluation sets were written by the team; one currency; single user; JSON session store is not concurrency-safe; one expense per claim; no receipt OCR; responses are templated.

## 13. Phase II ideas
LLM or embedding intent fallback with guarded response paraphrase; RAG over a longer PDF policy; multi-item claims; receipt upload and OCR; approver workflow with tool-calling; red-team and prompt-injection tests; AgentOps logging dashboard.

## 14. Submission checklist

**Code and repo**
- [ ] Each member has >= 5 meaningful commits on their own files (current history: 5 commits, all from one account) and one PR reviewed by a teammate
- [ ] Commit/PR links filled in the contribution matrix
- [ ] Tag `assignment-1` pushed

**Report (PDF, `06_Technical_Report/`)**
- [ ] 15 sections per `REPORT_OUTLINE.md`, cover page with all four names and reg. nos., date, GitHub URL, Stream URL
- [ ] Screenshots from BITS Prayogshala showing hostname and date
- [ ] Reproducibility block complete (Python version resolved, latency measured)
- [ ] AI-assistance disclosure included

**Video (stored separately, not in this repo)**
- [ ] 12-20 minutes, all four members speak and state name and reg. no. (the current plan totals 18 minutes)
- [ ] All seven use cases shown, no secrets on screen
- [ ] Link permissions tested from another account

## 15. AI-assistance disclosure (suggested wording)
"An AI assistant was used to scaffold the initial code structure and documentation. All members reviewed, modified, tested and can explain their modules." Edit this to match what the team actually did.

## 16. References
Fill in with the course materials and libraries actually used (FastAPI, Uvicorn, Vue 3, scikit-learn-style TF-IDF concepts, pytest) and any lecture references.
