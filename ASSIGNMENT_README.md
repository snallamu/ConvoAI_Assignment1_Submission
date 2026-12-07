# Conversational AI - Assignment 1 (Phase I): Expense Claim Assistant

Course S1-26_AIMLCZG521 | BITS Pilani WILP | Project #21 (Appendix A) | Repo: https://github.com/snallamu/ConvoAI_Assignment1

A task-oriented assistant that collects expense-claim details over several turns, applies a sample policy, flags missing documentation, answers policy questions with citations, and files a mock claim. Rule-based (no LLM, no GPU), synthetic data only.

## 1. Team and module split

| Member | Reg. No. / email | Module | Owns |
|---|---|---|---|
| Bharat M | 2025aa05641 (2025aa05641@wilp.bits-pilani.ac.in) | **M1 NLU** | `app/nlu.py`, `scripts/evaluate.py`, `data/eval_set.json`, `tests/test_nlu.py` |
| Rajeshkumar Pudi | 2025aa05763 (2025aa05763@wilp.bits-pilani.ac.in) | **M2 Policy knowledge** | `app/policy_retriever.py`, `app/rules.py`, `data/policy.json` |
| Saravanan Nallamuthu | 2025ab05285 (2025ab05285@wilp.bits-pilani.ac.in) | **M3 Dialogue management** | `app/state.py`, `app/dialogue.py`, `tests/test_scenarios.py` |
| Sweta Gaur | 2025aa05644 (2025aa05644@wilp.bits-pilani.ac.in) | **M4 Integration** | `app/claims.py`, `app/api.py`, `app/cli.py`, `app/config.py`, `app/factory.py`, `app/static/*`, `tests/test_edge_cases.py`, `tests/test_api.py`, `scripts/run_transcripts.py` |

Shared (all four): use cases, architecture, technical report, video intro and closing.

### Per-member report and video duties
| Member | Report sections to write | Video slot |
|---|---|---|
| Bharat | 7 (NLU walkthrough), 9 (metrics definitions + `metrics.json`) | 02:00-05:30 |
| Rajeshkumar | 7 (policy + rules), 6 (why TF-IDF and rules over LLM) | 05:30-09:00 |
| Saravanan | 5 (state design, pipeline), 7 (dialogue), 8 (transcripts) | 09:00-13:00 |
| Sweta | 10 (test table), 11 (limitations), 7 (integration, API, UI), reproducibility block | 13:00-17:00 |
| All | 1-4, 12-15 (cover, abstract, use cases, Phase II, matrix, AI disclosure, references) | 00:00-02:00 and 17:00-18:00 |

## 2. Deliverable folders

| Folder | Contents |
|---|---|
| `01_Problem_and_Use_Cases/` | `USE_CASES.md` - problem, users, objectives, FR1-FR8, seven use cases |
| `02_Architecture_and_Design/` | `ARCHITECTURE.md`, design-document PDF, component / class / state-machine diagrams (.dot, .svg, .png) |
| `03_Source_Code/` | Runnable project: `app/`, `data/`, `scripts/`, `tests/`, `requirements.txt`, setup scripts |
| `04_Testing_and_Evaluation/` | `metrics.json`, `evidence/` (pytest output, junit.xml, versions, environment, commit history) |
| `05_Conversation_Transcripts/` | `transcripts.md` (auto-generated for UC1-UC7) |
| `06_Technical_Report/` | `REPORT_OUTLINE.md` - 15-section outline plus mandatory reproducibility block; the final PDF goes here |
| `07_Contribution_Matrix/` | `CONTRIBUTION_MATRIX.md` with names and reg. nos. filled in |
| `08_Video_Plan_and_Links/` | `VIDEO_SCRIPT.md` and `VIDEO_LINK.md`. The meeting video itself is not included |

## 3. Run and verify
```bash
cd 03_Source_Code
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
EXPENSE_TODAY=2026-12-04 python -m pytest -v          # 28 tests
EXPENSE_TODAY=2026-12-04 python -m scripts.evaluate   # writes docs/metrics.json
EXPENSE_TODAY=2026-12-04 python -m scripts.run_transcripts   # writes docs/transcripts.md
python -m app.cli --verbose                           # terminal chat
uvicorn app.api:app --reload                          # web UI at http://127.0.0.1:8000/
```
Validated in this package layout: 28 passed; intent accuracy 1.0 (n=31), slot accuracy 1.0 (n=24), task completion 1.0, 3.0 average turns. Note these come from a team-written dev set, so they are optimistic.

## 4. Open items before submission
- [ ] Each member makes at least 5 meaningful commits on their own files plus one PR reviewed by a teammate. The current history has 5 commits, all from one account (`snallamu`), which does not match the matrix.
- [ ] Fill the commit/PR links in `07_Contribution_Matrix/`.
- [ ] Record the video (all four speak, 12-20 min, say name and reg. no.), upload to Stream, paste the URL in `08_Video_Plan_and_Links/VIDEO_LINK.md`, and test permissions from another account. Note the script's slots total 18 minutes.
- [ ] Capture screenshots from BITS Prayogshala (hostname and date visible) for the test table.
- [ ] Measure latency: 100 repeated `handle()` calls, report mean and p95 (required in the reproducibility block; not yet in the repo).
- [ ] Write the final report PDF into `06_Technical_Report/`, including the AI-assistance disclosure.
- [ ] Tag the snapshot: `git tag assignment-1 && git push origin assignment-1`.

## 5. Known limitations (state honestly in the report)
Rule-based NLU fails on unseen paraphrase; the evaluation sets were written by the team; one currency (CAD); single user; JSON session store is not concurrency-safe; one expense per claim; no receipt OCR.

## 6. Phase II ideas
LLM/embedding intent fallback with guarded paraphrase; RAG over a longer PDF policy; multi-item claims; receipt upload/OCR; approver workflow with tool-calling; red-team and prompt-injection tests; AgentOps logging dashboard.
