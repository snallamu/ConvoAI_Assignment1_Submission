# Source Code Walkthrough - Expense Claim Assistant

Every file under `03_Source_Code/`, what it does, and how a message flows through it. Line numbers refer to the files as they are in this package.

## 1. The big picture

A user message goes through four stages: **understand, decide, act, remember.**

```
 Web UI (app.js) / CLI (cli.py) / curl
          |  POST /chat {session_id, message}
          v
   api.py  ->  DialogueManager.handle()                       dialogue.py   (M3)
                 1. SessionStore.load(session_id)             state.py      (M3)
                 2. nlu.parse(message, today, expecting=...)  nlu.py        (M1)
                 3. _route(): pick a branch by intent
                       |- policy_question -> PolicyRetriever.search()   policy_retriever.py (M2)
                       |- claim intents   -> _apply -> _advance -> _summary
                       |                       \-> PolicyRules.evaluate()  rules.py (M2)
                       |- confirm         -> _submit -> ClaimService.create()  claims.py (M4)
                       \- check_status    -> ClaimService.get()               claims.py (M4)
                 4. SessionStore.save(state)
          v
   Reply{text, intent, stage, slots, pending_slot, trace}  -> JSON -> UI
```

Design choices that explain most of the code:
- **Rule-based NLU, no ML model.** Output is deterministic and every decision can be explained, and it runs offline.
- **State lives in a JSON file per session, not in memory.** The server can restart mid-conversation (a test checks this).
- **Policy numbers live in `data/policy.json`.** The rules engine and the retriever both read it, so the numbers are defined once.
- **`today` is injected.** Tests and transcripts pin it to 2026-12-04, so "yesterday" always means 2026-12-03.

## 2. File map

| File | Module / owner | Lines | One-line job |
|---|---|---|---|
| `app/config.py` | M4 Sweta Gaur | 18 | Paths, limits, the pinned-date hook |
| `app/nlu.py` | M1 Bharat M | 240 | Text to intent + entities |
| `app/policy_retriever.py` | M2 Rajeshkumar Pudi | 58 | TF-IDF search over policy sections |
| `app/rules.py` | M2 Rajeshkumar Pudi | 73 | Deterministic claim evaluation |
| `app/state.py` | M3 Saravanan Nallamuthu | 57 | Conversation state + JSON persistence |
| `app/dialogue.py` | M3 Saravanan Nallamuthu | 284 | The brain: routing, slot filling, replies |
| `app/claims.py` | M4 Sweta Gaur | 48 | SQLite mock back-end |
| `app/factory.py` | M4 Sweta Gaur | 24 | Builds and wires all components |
| `app/api.py` | M4 Sweta Gaur | 43 | FastAPI endpoints + serves the UI |
| `app/cli.py` | M4 Sweta Gaur | 27 | Terminal chat loop |
| `app/static/*` | M4 Sweta Gaur | 182 | Vue 3 chat page |
| `data/*.json` | shared | - | Policy, seed claims, evaluation set |
| `scripts/*.py` | M1 / M4 | - | Metrics, transcripts, design PDF |
| `tests/*.py` | all | - | Pytest suite (28 tests per the restore notes) |

Dependency direction (no cycles): `config` <- `claims`, `state`; `nlu`, `policy_retriever`, `rules` depend on nothing in the app; `dialogue` imports all of them; `factory` builds `dialogue`; `api` and `cli` import only `factory`.

---

## 3. `app/config.py` - central settings

| Name | Value | Used by |
|---|---|---|
| `BASE_DIR` | two levels up from this file (`03_Source_Code/`) | all paths |
| `DATA_DIR` | `BASE_DIR/data` | `claims.py`, `factory.py`, scripts |
| `SESSION_DIR` | env `SESSION_DIR`, else `BASE_DIR/sessions` | `factory.py` |
| `CLAIMS_DB` | env `CLAIMS_DB`, else `BASE_DIR/claims.db` | `factory.py` |
| `MAX_AMOUNT` | 10,000 | `dialogue._apply` rejects anything larger |
| `MAX_MESSAGE_CHARS` | 500 | `dialogue.handle` rejects longer input |
| `MAX_RETRIES` | 3 | out-of-scope replies before offering "cancel" |

`get_today()` returns `EXPENSE_TODAY` (ISO date) if set, otherwise the real date. Note that the API module reads `SESSION_DIR` and `CLAIMS_DB` at import time, which is why `test_api.py` reloads the modules after `monkeypatch.setenv`.

## 4. `app/nlu.py` - Module 1, natural-language understanding

`parse(text, today, expecting)` returns an `NLUResult(intent, entities, text, scores)`. `expecting` is the slot the bot just asked about (`"amount"`, `"receipt"`, ...). It changes how ambiguous replies are read.

### 4.1 Data classes
- `Entities`: `category`, `amount`, `date`, `date_error`, `receipt` (True / False / None), `claim_id`, `yes_no`, `alcohol`. `any_claim_entity()` is true if any claim-related entity was found. The intent logic uses it.
- `NLUResult`: bundles intent, entities, the normalised text and the raw keyword scores (kept for debugging).

### 4.2 Pipeline inside `parse()` (lines 190-240)
1. **`normalize`**: curly quotes to straight, whitespace collapsed.
2. **Claim ID**: `CLM-\d{3,}` is pulled out, uppercased, then **blanked from the working text** so its digits are not mistaken for an amount.
3. **`extract_date`**: tried in this order: "day before yesterday", "yesterday", "today", ISO `2026-12-01`, "N days ago", "last <weekday>", "5 Dec [2026]", "Dec 5 [2026]". It returns `(date, error, span)`. A bad calendar date such as 31 Feb raises `ValueError`, which is caught and returned as `date_error`. The matched **span is blanked** so date digits don't become the amount.
4. **Duration words removed** (`3 days`, `2 nights`, `5 km`, `hours`) before amount extraction. The text "hotel for 3 nights $200" must not give 3.
5. **`extract_amount`**: `$42` first, then `42 dollars/cad/bucks`, then a bare number. A bare number counts only if it is the **only** number and `allow_bare` is true (the bot just asked for the amount, or the message is a correction). A bare negative like `-20` is always treated as an amount attempt. That is how "-20 for lunch" reaches the "must be greater than zero" error.
6. **`extract_category`**: strips "not the taxi"-style phrases first, then picks the keyword that appears **earliest** in the sentence. "hotel, not the taxi" gives lodging.
7. **`extract_receipt`**: "no receipt / lost the receipt / don't have a receipt" gives False. "have the receipt / attached" gives True. Otherwise None. The "no" patterns are checked first.
8. **Alcohol** flag, and **`yes_no`** (exact match against the YES / NO sets, or a first word of yes/no in 3 words or fewer).
9. **Receipt-slot shortcut**: if the bot asked about the receipt and the reply has no other entity, a leading "yes/sure" means receipt=True and a leading "no/nope" means receipt=False.

### 4.3 Intent decision (an ordered `if` chain, first match wins)

| Order | Condition | Intent |
|---|---|---|
| 1 | empty text | `empty` |
| 2 | cancel words and no claim entity | `cancel` |
| 3 | claim ID present, or status score >= 2 | `check_status` |
| 4 | has entity and correction words (and not a policy-style question) | `correction` |
| 5 | policy score >= 2 and >= claim score, and (has "?" or no entity or policy score > 2) | `policy_question` |
| 6 | claim score > 0 or has entity | `submit_claim` if claim score > 0, else `provide_info` |
| 7 | yes / no | `confirm` / `deny` |
| 8 | greeting regex / help regex | `greeting` / `help` |
| 9 | none of the above | `out_of_scope` |

Scores come from `_score`: the sum of weights of the keyword phrases found as **substrings** (`POLICY_WORDS`, `CLAIM_WORDS`, `STATUS_WORDS`). Order matters. A bare "yes" falls through to step 7 only because it has no entity and no score.

### 4.4 Worked examples (executed against this code with today = 2026-12-04)

| Input (expecting) | Intent | Entities | Why |
|---|---|---|---|
| "I spent $42 on lunch yesterday" | `submit_claim` | meals, 42.0, 2026-12-03 | "spent" scores 2 on the claim table |
| "actually it was 45" (amount) | `correction` | amount 45.0 | "actually" matches CORRECTION and the bare 45 is allowed |
| "What is the hotel limit?" | `policy_question` | category lodging | policy score 4 ("limit" 3 + "what is" 1), claim 0 |

### 4.5 Known weaknesses (from the restore notes, section 6)
Two `$` amounts in one message take the first. Keyword scoring uses substring matching, so "cap" matches inside "escape". Both are listed as known limitations or fixable with tests.

## 5. `app/policy_retriever.py` - Module 2a, TF-IDF policy search

Built from scratch, with no search library.

**Setup (`__init__`)**
1. Load `policy.json` and take its `sections`.
2. For each section, tokenise `title + keywords + text`. `tokenize` lowercases, splits on `[a-z0-9]+`, drops stop-words (`STOP`), and does crude stemming (a trailing "s" is dropped from words longer than 3 characters).
3. Document frequency `df` per term, then `idf = ln((1+n)/(1+df)) + 1` (smoothed, always positive).
4. Each section becomes a unit-length vector of `tf * idf` weights (`_vec`).

**Query (`search(query, category_hint, k=2)`)**
1. Vectorise the query the same way.
2. Score = dot product with each section vector (equal to cosine similarity because both are normalised).
3. If `category_hint` matches a section's `category`, add **+0.30**. This is how "what is the limit for that?" resolves to the right section.
4. Sort. If the best score is below `threshold` (0.08), return `[]`, which means "not in policy".
5. Otherwise return up to `k=2` sections whose score is at least **80% of the top score**, so two near-equal sections are both shown.

The dialogue layer appends `[Policy <id> - <title>]` to each answer. Those are the citations.

## 6. `app/rules.py` - Module 2b, deterministic rules engine

`PolicyRules` loads the numbers from `policy.json`: currency, `claim_window_days` (30), `receipt_threshold` (25), and per-category limit, unit, receipt rule and section.

- `receipt_required(cat, amount)`: True if the category's rule is `"always"`, otherwise True only when `amount > 25`.
- `evaluate(cat, amount, date, receipt, today, alcohol)` returns an `Evaluation(status, eligible_amount, issues)`:

| Check | Issue code | Status it adds | Eligible amount |
|---|---|---|---|
| expense older than 30 days | `EXPIRED` (1.1) | `EXPIRED` | unchanged |
| amount > category limit | `OVER_LIMIT` (category section) | `NEEDS_APPROVAL` | capped at the limit (flights show a pre-approval message instead) |
| receipt required and not provided | `MISSING_RECEIPT` (1.2) | `PENDING_DOCS` | unchanged |
| alcohol flag | `ALCOHOL` (2.1) | none (advisory only) | unchanged |

The final status is the **highest priority** present: `EXPIRED (4) > NEEDS_APPROVAL (3) > PENDING_DOCS (2) > READY (1)`. `Evaluation.submittable` is False only for `EXPIRED`. `status_text` maps each code to the user-facing phrase.

Worked example: dinner, 58, 2 days old, receipt provided. Age 2 is fine. 58 > 50, so the limit issue is raised, eligible = 50 and status = `NEEDS_APPROVAL`. A receipt is present, so no hold. After "actually 45", 45 <= 50 and the receipt is provided, so the result is `READY`. That is use case UC3.

## 7. `app/state.py` - Module 3a, state and persistence

`ConversationState` (a dataclass) holds:
- `stage`: `idle`, `collecting`, `confirming`, `done`
- `slots`: `category`, `amount`, `date`, `receipt`
- `flags`: for example `{"alcohol": True}`
- `pending_slot`: what the bot last asked for (`category`, `amount`, `date`, `receipt`, `confirm`)
- `last_category`, `last_claim_id`: memory for follow-ups ("that", "status")
- `retries`, `turn`, `history` (capped at 40 entries by the dialogue manager)

`reset_claim()` clears slots, flags, pending slot and retries, but keeps `last_category` and `last_claim_id`.

`SessionStore` writes one JSON file per session. `_path` replaces any character outside `[A-Za-z0-9_-]` with `_`, so a session id of `../../evil` cannot escape the folder (there is a test). A corrupted file is ignored and a fresh state is returned.

## 8. `app/dialogue.py` - Module 3b, the dialogue manager

### 8.1 `handle(session_id, message)`
1. Load state, `turn += 1`.
2. If the message exceeds 500 characters: reply "too long", intent `invalid_input`, no NLU.
3. Otherwise `nlu.parse(..., expecting=st.pending_slot)`, then `_route`.
4. Append the user and assistant turns to the history (last 40 kept), save the state.
5. Build a `trace` (turn, intent, non-empty entities), log it, and return a `Reply`.

### 8.2 `_route(st, nlu)` - the intent switch

| Intent | Behaviour |
|---|---|
| `empty` | Ask for a message |
| `cancel` | Reset the claim, stage `idle` |
| `greeting`, `help` | Help text + a "Back to your claim: <question>" hint if a claim is in progress |
| `check_status` | `_status`, plus the resume hint |
| `policy_question` | `_policy`, plus the resume hint |
| `confirm` | If stage is `confirming`: `_submit`. Otherwise "nothing to confirm yet" |
| `deny` | If `confirming`: back to `collecting`, ask what to change. Otherwise a polite "Okay" |
| `submit_claim`, `provide_info`, `correction` | The slot-filling path (8.3) |
| anything else (`out_of_scope`) | Mid-claim: "Sorry, I didn't catch that" plus the pending question; after 3 in a row, offer cancel/help. Outside a claim: the "I can only help with..." message |

The resume hint is what makes UC6 work. A policy question in the middle of a claim is answered, and then the pending question is repeated.

### 8.3 Slot-filling path
1. If the stage is `idle` or `done`, reset the claim and set the stage to `collecting`.
2. **`_apply`** writes entities into slots and returns `(changes, errors)`:
   - category: updates `last_category` as well
   - amount: rejects `<= 0` and `> 10,000`, otherwise stores it
   - date: `date_error` produces "couldn't read the date", a future date is rejected, otherwise stored
   - receipt: stored if it differs
   - alcohol: sets `flags["alcohol"]`
3. Build a prefix: errors are joined as the message, or "Updated amount: CAD 58.00 -> CAD 45.00." when a **previously filled** slot changed. If the date changed and is older than 30 days, add the "Heads-up ... outside the 30-day window" warning.
4. If already `confirming` and the user said yes with no changes and no errors, submit.
5. Retry counter: reset when something changed or no error occurred; otherwise incremented. If an error happened while confirming, the pending slot stays as it was.
6. **`_advance`** calls `_missing`, which walks `SLOT_ORDER = category, amount, date, receipt`. The receipt is asked for **only when** `rules.receipt_required(...)` is true and the receipt is still unknown. If something is missing, the stage is `collecting` and `_question` asks for it. Otherwise the stage is `confirming` and `_summary` is shown.

### 8.4 Summary, submit, policy, status
- **`_summary`**: calls `rules.evaluate`, then prints category, amount, date, receipt (Provided / Not provided / Not required), the policy status and one bullet per issue with its section. For `EXPIRED` it refuses and says to correct the date or cancel. If the eligible amount differs from the claimed amount, an "Eligible without approval" line is added.
- **`_submit`**: re-evaluates (state could have changed), blocks `EXPIRED`, picks a next-step note per status (10 business days / manager notified / upload receipt within 14 days), calls `ClaimService.create`, stores `last_claim_id`, sets the stage to `done` and clears the slots.
- **`_policy`**: picks a **category hint** in this order: category named in the question, then (if the question contains that/it/this/those/there) the slot or last category, then the claim in progress. Otherwise none, so an unrelated question like "how long until I get paid?" is not biased. It then calls `retriever.search`. No hit gives a "couldn't find that" message. Each hit is returned as `text [Policy id - title]` and updates `last_category`.
- **`_status`**: uses the claim id in the message, or `last_claim_id`. It asks "which claim?" if there is none, reports "couldn't find" for unknown ids, and otherwise prints category, amount, date, status and note.

## 9. `app/claims.py` - Module 4a, mock back-end

`ClaimService` opens SQLite (`check_same_thread=False` so FastAPI threads can share it), creates the `claims` table, and **seeds it from `data/seed_claims.json`** if the table is empty. `_next_id` takes `MAX(number) + 1` (starting at 1001, so new claims begin at **CLM-1004** after the three seeds). `create(...)` inserts and returns the record. `get(id)` is case-insensitive and decodes the stored issue codes from JSON. It stands in for a real ERP API.

## 10. `app/factory.py`, `app/api.py`, `app/cli.py`, `app/static/*`

- **`factory.build_manager(session_dir, db_path, today)`**: the single place where dependencies are built. Tests pass temp paths and a fixed date. Production passes nothing and gets the config defaults.
- **`api.py`**: FastAPI app. Endpoints: `GET /health`, `POST /chat` (body `session_id` max 64, `message` max 2000, returns `Reply.to_dict()`), `POST /reset/{session_id}`, `/` redirects to `/ui/`. The static folder is mounted at `/ui`. Run: `uvicorn app.api:app --reload`.
- **`cli.py`**: loops on `input()`, calls `dm.handle`, prints `.text`. `--verbose` turns on INFO logging so the NLU trace is printed. Exit with quit / exit / Ctrl-C.
- **`static/index.html`, `app.js`, `style.css`, `vendor/vue.global.prod.js`**: a Vue 3 page with no build step. `app.js` keeps a session id in `sessionStorage`, POSTs each message to `/chat`, and shows the bot text plus a side panel with stage, slots and the entity trace. Quick-reply buttons depend on `pending_slot` (receipt, confirm, category, date). "New session" calls `/reset/<id>` and creates a new id.

## 11. Data files

- **`policy.json`**: currency, window (30 days), receipt threshold (25), five category rules, and ten policy sections (1.1 to 3.3) with `keywords` and `text` for retrieval.
- **`seed_claims.json`**: CLM-1001 (paid), CLM-1002 (pending approval, lodging over limit), CLM-1003 (on hold, missing receipt). They are used by the status demos and tests.
- **`eval_set.json`**: labelled `intents` pairs (31) and `slots` pairs (24 slot values) for `scripts/evaluate.py`.

## 12. Scripts and tests

**Scripts** (run from `03_Source_Code/`, they write to `docs/`)
- `scripts/evaluate.py`: intent accuracy and slot accuracy over the eval set, then five scripted end-to-end flows for task completion and average turns. Writes `docs/metrics.json`. Restore notes: 1.0 / 1.0 / 1.0 / 3.0.
- `scripts/run_transcripts.py`: replays use cases UC1-UC7, edge cases NEG1-NEG9 and the unrecognised-reply case NEG10, writing `docs/transcripts.md`.
- `scripts/build_design_doc.py`: builds the design PDF with reportlab and PIL. Its diagram paths need updating for this folder layout.

**Tests** (`conftest.py` provides `dm`, a manager on temp storage with today = 2026-12-04, and `chat(*messages)`, which returns the replies)
- `test_nlu.py`: dates, amount formats, intents, claim id.
- `test_scenarios.py`: UC1 to UC7, category correction, and state surviving a "restart" with a second manager.
- `test_edge_cases.py`: invalid amounts, future date, bad calendar date, unknown claim, off-topic, blank, expired claim, over-long message, repeated misunderstanding, cancel, path traversal, alcohol.
- `test_api.py`: `/health`, `/chat`, `/reset`, and the UI and Vue files being served.

## 13. End-to-end flows, step by step

### Flow A - UC1, a full claim (today = 2026-12-04)
| Turn | User says | NLU result | State after | Bot |
|---|---|---|---|---|
| 1 | "I spent $42 on lunch yesterday" | `submit_claim`; meals, 42.0, 2026-12-03 | `collecting`, pending `receipt` (42 > 25 so a receipt is needed) | "A receipt is required for this meals expense. Do you have it?" |
| 2 | "yes" (expecting receipt) | `provide_info`; receipt True | `confirming`, pending `confirm` | Summary, policy "Ready for processing" |
| 3 | "yes" | `confirm` | `done`, slots cleared | "Claim submitted! Reference: CLM-1004" |

### Flow B - UC3, a correction
1. "dinner for $58 on 2026-12-02 and I have the receipt" fills everything, so the summary shows 58 > 50 and "Pending manager approval" with "Eligible without approval: CAD 50.00".
2. "actually it was 45": `correction` (the bare number is allowed). `_apply` records `amount 58 -> 45`, the prefix says "Updated amount: CAD 58.00 -> CAD 45.00", and the new summary shows "Ready for processing".
3. "yes": submitted with status "Ready for processing".

### Flow C - UC6, a policy question in the middle of a claim
1. "claim a taxi ride": category transport, pending `amount`.
2. "what's the limit for that?": `policy_question`. "that" gives the hint transport, so Policy 2.2 (CAD 100) ranks first. `_route` appends "Back to your claim: How much was it (in CAD)?".
3. "$80": the slot is filled and the bot asks for the date. The slots survived the interruption.

### Flow D - expired claim
"lunch $30 on 2026-09-01": the date is read, `_apply` stores it, and a "Heads-up: ... outside the 30-day window" line is added. The summary gets status `EXPIRED` and refuses. A later "yes" gets "I can't submit this claim..." and no claim is created.

## 14. Things worth knowing before the demo
1. **pytest is not installed on this machine's Python 3.14**, so I could not re-run the suite here. I did run `nlu.parse` directly and the three examples in 4.4 match. Install with `pip install -r requirements.txt`, then `EXPENSE_TODAY=2026-12-04 python -m pytest -q`, and expect 28 passed per your notes.
2. The weaknesses from the restore notes still apply: first-`$`-wins on two amounts, substring keyword matching, a generic "limit for that?" with no context landing on Policy 3.1, and the flight "eligible 800" line shown next to the pre-approval message.
3. Latency (100 repeated `handle()` calls, mean and p95) is still not measured.
