# Architecture (D2)

## High-level / component diagram (Mermaid - render in GitHub or export as PNG for the report)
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
## User-to-response pipeline (one turn)
1. **Input guard** - empty / >500 chars rejected.  2. **Preprocess** - unicode quotes, whitespace.
3. **NLU** - dates, amounts, category, receipt, claim-id, yes/no; weighted keyword intent scoring; the slot the bot just asked
   about (`pending_slot`) is passed in so bare answers ("45") are interpreted correctly.
4. **Route by intent** - cancel / help / status / policy / confirm / deny / claim-flow.
5. **Slot update** - validate (amount > 0 and <= 10,000; date not future), record *changes* (old -> new) = corrections.
6. **Next action** - missing slot -> ask; all filled -> evaluate with rules engine -> summary -> confirm -> submit via claim service.
7. **Persist state** - JSON per session; **respond** with template; log trace.

## Dialogue state design
`ConversationState`: `stage` (idle|collecting|confirming|done), `slots{category,amount,date,receipt}`, `pending_slot`,
`flags{alcohol}`, `last_category` (topic memory for "that"), `last_claim_id`, `retries`, `history[-40:]`.
Context is carried by (a) persisted slots, (b) `pending_slot` for elliptical answers, (c) `last_category` for policy follow-ups.

## Module interfaces
| Module | Owner | Interface |
|---|---|---|
| nlu | M1 - Bharat M (2025aa05641) | `parse(text, today, expecting) -> NLUResult(intent, Entities)` |
| policy_retriever | M2 - Rajeshkumar Pudi (2025aa05763) | `PolicyRetriever.search(query, category_hint, k) -> [(section, score)]` |
| rules | M2 - Rajeshkumar Pudi (2025aa05763) | `PolicyRules.evaluate(cat, amount, date, receipt, today, alcohol) -> Evaluation(status, eligible_amount, issues)` |
| state | M3 - Saravanan Nallamuthu (2025ab05285) | `SessionStore.load/save/delete(session_id)` |
| dialogue | M3 - Saravanan Nallamuthu (2025ab05285) | `DialogueManager.handle(session_id, message) -> Reply` |
| claims | M4 - Sweta Gaur (2025aa05644) | `ClaimService.create(...) -> dict`, `.get(claim_id)` |
| api, cli, factory, config, static/ (Vue 3 UI) | M4 - Sweta Gaur (2025aa05644) | `POST /chat`, `POST /reset/{id}`, `GET /health`, `build_manager()` |

## Technology decision table
| Decision | Choice | Why | Trade-off |
|---|---|---|---|
| Intent/entities | Rule-based + regex | Deterministic, offline, explainable, zero cost, easy unit tests | Brittle to unseen phrasing -> Phase II: add embedding/LLM fallback |
| Policy QA | Hand-written TF-IDF retrieval + section citations | Policy is small; citations are mandatory; no vector DB needed | No semantic matching of paraphrases |
| Compliance decisions | Deterministic rules engine (not LLM) | Financial rules must be exact and auditable | Rules must be maintained by hand |
| State | JSON file per session | Simple, inspectable, survives restarts | Not concurrent-safe -> Redis/DB in Phase II |
| Back-end | SQLite mock claim service | Realistic persistence, zero setup | Single-node |
| Interface | Vue 3 SPA (no build step) + FastAPI + CLI | Live state panel makes context carry-over visible in the demo; Vue bundled locally so the lab needs no npm | No auth, single user |
| Responses | Templates | Predictable, no hallucination | Less fluent -> Phase II: LLM paraphrase with guardrails |
