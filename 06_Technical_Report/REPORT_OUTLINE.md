# Technical report outline (PDF) - paste real content/screenshots from BITS Prayogshala runs
1. Cover: title, course S1-26_AIMLCZG521, four members: Bharat M (2025aa05641), Rajeshkumar Pudi (2025aa05763), Saravanan Nallamuthu (2025ab05285), Sweta Gaur (2025aa05644), date, GitHub URL, Stream URL
2. Abstract (150 words)  3. Problem, users, objectives, requirements (docs/USE_CASES.md)  4. Five+ use-case table
5. Architecture: diagram (export from ARCHITECTURE.md), pipeline, state design, module interfaces, technology table
6. Design choices and trade-offs (why rules over LLM, TF-IDF, SQLite; what you would change)
7. Implementation walkthrough per module with code excerpts + screenshots (Prayogshala terminal showing hostname/date)
8. Conversation transcripts (docs/transcripts.md)  9. Evaluation: metrics definitions + docs/metrics.json + test table
10. Test table: ID | scenario | input | expected | actual | pass/fail | screenshot (>= 7 tests, >= 2 negative)
11. Limitations & defects  12. Phase II extension  13. Contribution matrix  14. AI-assistance disclosure  15. References
## Reproducibility block (mandatory)
Python 3.12.x; pytest 8.x; fastapi 0.115.0; uvicorn 0.30.6; model: none (rule-based, no quantisation/GPU);
test workload: tests/ + data/eval_set.json; pinned date EXPENSE_TODAY=2026-12-04; measure latency with 100 repeated `handle()` calls and report mean/p95.
## Known limitations (state honestly)
Rule-based NLU fails on paraphrase it was not written for; evaluation sets were written by the team (dev-set, optimistic);
one currency; single user; JSON store not concurrency-safe; one expense per claim; no OCR of receipts.
## Phase II ideas
LLM/embedding intent fallback + guarded response paraphrase; RAG over a longer PDF policy; multi-item claims; receipt upload/OCR;
approver workflow with tool-calling; red-team/security tests, prompt-injection filters, AgentOps logging dashboards (L9-L16).
## AI-assistance disclosure (example wording)
"An AI assistant was used to scaffold the initial code structure and documentation. All members reviewed, modified, tested and can explain their modules."
