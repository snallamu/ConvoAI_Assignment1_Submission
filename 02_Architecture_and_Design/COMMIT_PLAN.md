# Commit plan - who commits what, in which order

Course S1-26_AIMLCZG521 Conversational AI - Assignment 1 (Expense Claim Assistant)

## 1. Purpose and ground rules
The report template asks for **at least 5 meaningful commits per member and a reviewed pull request**. The current history does not show this (`04_Testing_and_Evaluation/evidence/commit_history.txt`: 4 commits, one account). This plan lands the existing files as small, module-by-module commits, each from the member who owns that module, through reviewed PRs.

Rules (please keep them):
1. **Each member commits from their own GitHub account** with their own `git config user.name` / `user.email` (the `@wilp.bits-pilani.ac.in` address).
2. **No back-dating and no `--author` for someone else.** Commit dates must be real; the history is evidence.
3. **Only commit what you can explain.** Read, run and, where it helps, improve your module before you commit it; the video asks each member to explain their own code.
4. **Merge with "Create a merge commit"** (not squash) so every commit survives in `main`.
5. **Another member reviews every PR** (reviewer column below) and leaves at least one comment or approval.
6. Commit messages use the `type(scope): summary` style shown below (feat, fix, test, docs, chore, data).

**Assumption:** the repository is new or empty (for example `ConvoAI_Assignment1_Submission`) and has the numbered layout (`01_...` to `08_...`). If you stay in the existing repo (`expense_assistant/` folder), first restructure with one PR using `git mv`, then use this plan for the follow-up commits (fixes, tests, docs) instead.

## 2. One-time setup (each member)
```bash
git clone https://github.com/<owner>/<repo>.git && cd <repo>
git config user.name  "<your name as on GitHub>"
git config user.email "<your reg. no.>@wilp.bits-pilani.ac.in"
```
Saravanan (owner) adds the other three as collaborators (Settings > Collaborators) and turns on "Require a pull request before merging" for `main`.

## 3. Merge order (matters, because later files import earlier ones)
| Step | PR | Branch | Author | Reviewer | Commits | Why it comes here |
|---|---|---|---|---|---|---|
| - | push to main | `main (owner pushes first)` | Saravanan Nallamuthu | - | 2 | Skeleton and README so everyone can clone and branch |
| 1 | PR1 | `m4-config` | Sweta Gaur | Saravanan Nallamuthu | 2 | `config.py` is imported by `claims.py` and others |
| 2 | PR2 | `m2-policy` | Rajeshkumar Pudi | Bharat M | 4 | Policy data/rules have no app dependencies except config |
| 3 | PR3 | `m1-nlu` | Bharat M | Rajeshkumar Pudi | 3 | `nlu.py` is standalone; its tests run without fixtures |
| 4 | PR4 | `m3-state` | Saravanan Nallamuthu | Sweta Gaur | 1 | `state.py` is standalone |
| 5 | PR5 | `m3-dialogue` | Saravanan Nallamuthu | Bharat M | 1 | `dialogue.py` imports nlu, retriever, rules, claims, state |
| 6 | PR6 | `m4-interfaces` | Sweta Gaur | Rajeshkumar Pudi | 4 | `factory.py` imports dialogue and everything below it |
| 7 | PR7 | `m4-tests` | Sweta Gaur | Saravanan Nallamuthu | 2 | `conftest.py` imports `factory`, so after PR6 |
| 8 | PR8 | `m3-scenarios` | Saravanan Nallamuthu | Rajeshkumar Pudi | 1 | Scenario tests need the whole stack and `conftest.py` |
| 9 | PR9 | `m1-evaluation` | Bharat M | Sweta Gaur | 3 | `evaluate.py` imports `factory`, `nlu`, config |
| 10 | PR10 | `m4-transcripts-evidence` | Sweta Gaur | Bharat M | 2 | Needs the generator output to exist |
| 11 | PR11 | `docs-problem` | Bharat M | Saravanan Nallamuthu | 1 | Documents - any time after PR8 |
| 12 | PR12 | `docs-architecture` | Rajeshkumar Pudi | Sweta Gaur | 3 | Documents describe merged code |
| 13 | PR13 | `docs-report` | Saravanan Nallamuthu | Rajeshkumar Pudi | 2 | Report quotes merged code and results |
| 14 | PR14 | `docs-contribution` | Sweta Gaur | Saravanan Nallamuthu | 1 | Contribution links can only be added after the PRs exist |
| 15 | PR15 | `docs-video` | Rajeshkumar Pudi | Bharat M | 1 | Video script refers to merged modules |

Commit totals: Saravanan Nallamuthu 7, Sweta Gaur 11, Rajeshkumar Pudi 8, Bharat M 7. Pull requests: Sweta Gaur 5, Rajeshkumar Pudi 3, Bharat M 3, Saravanan Nallamuthu 4.

## 4.1 Bharat M (2025aa05641) - M1 NLU

**PR3 - branch `m1-nlu` - reviewer: Rajeshkumar Pudi** (phase 1 Modules)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(nlu): add normalisation, entity extractors and intent decision chain` | `03_Source_Code/app/nlu.py` |
| 2 | `test(nlu): add unit tests for dates, amount formats, intents and claim IDs` | `03_Source_Code/tests/test_nlu.py` |
| 3 | `data(nlu): add labelled intent and slot evaluation set` | `03_Source_Code/data/eval_set.json` |

**PR9 - branch `m1-evaluation` - reviewer: Sweta Gaur** (phase 4 Evaluation)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(eval): add intent, slot and task-completion evaluation script` | `03_Source_Code/scripts/evaluate.py` |
| 2 | `docs(eval): add metrics.json from the pinned-date run` | `04_Testing_and_Evaluation/metrics.json` |
| 3 | `docs(evidence): add environment, versions, junit and pytest output` | `04_Testing_and_Evaluation/evidence/*` |

**PR11 - branch `docs-problem` - reviewer: Saravanan Nallamuthu** (phase 5 Documents)

| # | Commit message | Files |
|---|---|---|
| 1 | `docs(problem): add problem definition, use cases and PDF` | `01_Problem_and_Use_Cases/USE_CASES.md`<br>`01_Problem_and_Use_Cases/Problem_and_Use_Cases.pdf` |

## 4.2 Rajeshkumar Pudi (2025aa05763) - M2 Policy knowledge

**PR2 - branch `m2-policy` - reviewer: Bharat M** (phase 1 Modules)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(policy): add policy knowledge base (limits, receipt rules, sections)` | `03_Source_Code/data/policy.json` |
| 2 | `feat(retrieval): add TF-IDF policy retriever with citations and category hint` | `03_Source_Code/app/policy_retriever.py` |
| 3 | `feat(rules): add deterministic rules engine (limit, receipt, window, alcohol)` | `03_Source_Code/app/rules.py` |
| 4 | `test(policy): add retriever and rules unit tests  [NEW FILE - Rajeshkumar writes it]` | `03_Source_Code/tests/test_policy.py` |

**PR12 - branch `docs-architecture` - reviewer: Sweta Gaur** (phase 5 Documents)

| # | Commit message | Files |
|---|---|---|
| 1 | `docs(architecture): add architecture, module interfaces and decision table` | `02_Architecture_and_Design/ARCHITECTURE.md`<br>`02_Architecture_and_Design/diagrams/*` |
| 2 | `docs(design): add design-document generator and PDF` | `03_Source_Code/scripts/build_design_doc.py`<br>`02_Architecture_and_Design/Design_Document_Expense_Claim_Assistant.pdf` |
| 3 | `docs(flows): add business and source-code flow charts` | `02_Architecture_and_Design/Flowcharts_Business_and_Code.pdf`<br>`02_Architecture_and_Design/Flowchart_1_Business_Flow.png`<br>`02_Architecture_and_Design/Flowchart_2_Code_Call_Flow.png` |

**PR15 - branch `docs-video` - reviewer: Bharat M** (phase 5 Documents)

| # | Commit message | Files |
|---|---|---|
| 1 | `docs(video): add video script and link placeholder` | `08_Video_Plan_and_Links/VIDEO_SCRIPT.md`<br>`08_Video_Plan_and_Links/VIDEO_LINK.md` |

## 4.3 Saravanan Nallamuthu (2025ab05285) - M3 Dialogue (repo owner)

**Direct commits to `main`** (phase 0 Bootstrap)

| # | Commit message | Files |
|---|---|---|
| 1 | `chore: add repository skeleton, .gitignore and dependency pins` | `03_Source_Code/.gitignore`<br>`03_Source_Code/requirements.txt`<br>`03_Source_Code/.env.example`<br>`03_Source_Code/setup_and_run.bat`<br>`03_Source_Code/setup_and_run.sh`<br>`03_Source_Code/docs/.gitkeep`<br>`03_Source_Code/app/__init__.py`<br>`03_Source_Code/tests/__init__.py` |
| 2 | `docs: add project README with team, module split and run instructions` | `README.md`<br>`03_Source_Code/README.md` |

**PR4 - branch `m3-state` - reviewer: Sweta Gaur** (phase 1 Modules)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(state): add ConversationState and path-safe JSON SessionStore` | `03_Source_Code/app/state.py` |

**PR5 - branch `m3-dialogue` - reviewer: Bharat M** (phase 2 Orchestration)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(dialogue): add DialogueManager routing, slot filling, corrections and policy answers` | `03_Source_Code/app/dialogue.py` |

**PR8 - branch `m3-scenarios` - reviewer: Rajeshkumar Pudi** (phase 3 Tests)

| # | Commit message | Files |
|---|---|---|
| 1 | `test(scenarios): add UC1-UC7 scenario tests and restart-persistence test` | `03_Source_Code/tests/test_scenarios.py` |

**PR13 - branch `docs-report` - reviewer: Rajeshkumar Pudi** (phase 5 Documents)

| # | Commit message | Files |
|---|---|---|
| 1 | `docs(walkthrough): add source-code walkthrough (md and PDF)` | `02_Architecture_and_Design/SOURCE_CODE_WALKTHROUGH.md`<br>`02_Architecture_and_Design/Source_Code_Walkthrough.pdf` |
| 2 | `docs(report): add technical report PDF and outline` | `06_Technical_Report/Technical_Report.pdf`<br>`06_Technical_Report/REPORT_OUTLINE.md` |

## 4.4 Sweta Gaur (2025aa05644) - M4 Integration

**PR1 - branch `m4-config` - reviewer: Saravanan Nallamuthu** (phase 1 Modules)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(config): add central settings and EXPENSE_TODAY date pinning` | `03_Source_Code/app/config.py` |
| 2 | `feat(claims): add SQLite mock claim service with seed data` | `03_Source_Code/app/claims.py`<br>`03_Source_Code/data/seed_claims.json` |

**PR6 - branch `m4-interfaces` - reviewer: Rajeshkumar Pudi** (phase 2 Orchestration)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(factory): add dependency wiring (build_manager)` | `03_Source_Code/app/factory.py` |
| 2 | `feat(api): add FastAPI chat, reset and health endpoints` | `03_Source_Code/app/api.py` |
| 3 | `feat(cli): add terminal chat client with --verbose NLU trace` | `03_Source_Code/app/cli.py` |
| 4 | `feat(ui): add Vue 3 chat page with live state panel` | `03_Source_Code/app/static/index.html`<br>`03_Source_Code/app/static/app.js`<br>`03_Source_Code/app/static/style.css`<br>`03_Source_Code/app/static/vendor/*` |

**PR7 - branch `m4-tests` - reviewer: Saravanan Nallamuthu** (phase 3 Tests)

| # | Commit message | Files |
|---|---|---|
| 1 | `test: add shared fixtures and API tests` | `03_Source_Code/tests/conftest.py`<br>`03_Source_Code/tests/test_api.py` |
| 2 | `test(edge): add negative and edge-input tests` | `03_Source_Code/tests/test_edge_cases.py` |

**PR10 - branch `m4-transcripts-evidence` - reviewer: Bharat M** (phase 4 Evaluation)

| # | Commit message | Files |
|---|---|---|
| 1 | `feat(transcripts): add transcript generator for UC1-UC7 and negative cases` | `03_Source_Code/scripts/run_transcripts.py` |
| 2 | `docs(transcripts): add generated transcripts (md) and PDF` | `05_Conversation_Transcripts/transcripts.md`<br>`05_Conversation_Transcripts/Conversation_Transcripts.pdf` |

**PR14 - branch `docs-contribution` - reviewer: Saravanan Nallamuthu** (phase 5 Documents)

| # | Commit message | Files |
|---|---|---|
| 1 | `docs(contribution): add contribution matrix (md and PDF) and commit plan` | `07_Contribution_Matrix/CONTRIBUTION_MATRIX.md`<br>`07_Contribution_Matrix/Contribution_Matrix.pdf`<br>`07_Contribution_Matrix/COMMIT_PLAN.md` |

## 5. Commands for one PR (example: Bharat, PR3)
```bash
git checkout main && git pull
git checkout -b m1-nlu
# copy the file(s) of commit 1 into place, then:
git add 03_Source_Code/app/nlu.py
git commit -m "feat(nlu): add normalisation, entity extractors and intent decision chain"
git add 03_Source_Code/tests/test_nlu.py
git commit -m "test(nlu): add unit tests for dates, amount formats, intents and claim IDs"
git add 03_Source_Code/data/eval_set.json
git commit -m "data(nlu): add labelled intent and slot evaluation set"
cd 03_Source_Code && EXPENSE_TODAY=2026-12-04 python -m pytest tests/test_nlu.py -q && cd ..
git push -u origin m1-nlu
# open a Pull Request on GitHub: base main, compare m1-nlu, reviewer = Rajeshkumar Pudi
```
For a finer history, build a big file in steps (for example `nlu.py`: dates first, then amounts, then intent scoring) and commit after each step with `git add -p`; that is more honest evidence of how the module grew.

**PR description template:** what the module does; files; how to run its tests (command and result); one challenge and how it was solved (this feeds the contribution matrix); screenshot of the test run.

**Reviewer checklist:** runs locally; tests pass; no secrets, `.db`, `sessions/` or `__pycache__` committed; names, docstrings and comments are clear; at least one review comment left.

## 6. Suggested new tests for `tests/test_policy.py` (Rajeshkumar writes these; M2 currently has no test file)
- `search("hotel limit")` returns section 2.3 first; `search("receipt for a taxi")` returns 1.2 or 2.2.
- `search("what is the limit for that?", category_hint="lodging")` returns 2.3 first (the +0.30 boost).
- `search("xyzzy plugh")` returns `[]` (below the 0.08 threshold).
- `evaluate("meals", 58, today-2, True, today)` gives `NEEDS_APPROVAL` and eligible 50.
- `evaluate("transport", 35, today-3, None, today)` gives `PENDING_DOCS`.
- `evaluate("meals", 30, today-95, True, today)` (older than 30 days) gives `EXPIRED` and `submittable` is False.
- Alcohol flag adds an `ALCOHOL` issue without changing the status.

## 7. After all PRs are merged
1. Regenerate `04_Testing_and_Evaluation/evidence/commit_history.txt`: `git log --pretty=format:'%h | %an | %ad | %s' --date=short > 04_Testing_and_Evaluation/evidence/commit_history.txt` (Sweta, small follow-up commit).
2. Check balance: `git shortlog -sne --no-merges` (each member at least 5) and `git log --merges --oneline` (PRs).
3. Paste each member's PR and commit URLs into `CONTRIBUTION_MATRIX.md` and the PDF (Sweta, PR14 follow-up).
4. Tag the snapshot: `git tag assignment-1 && git push origin assignment-1` (Saravanan).
5. Do not force-push `main`.
