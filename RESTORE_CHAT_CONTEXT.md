# Chat restore file - ConvoAI Assignment 1 (Expense Claim Assistant)

**Chats covered:** 2026-12-06 (first chat) and 2026-12-07 (second chat, in VS Code on the user's machine). **Last updated:** 2026-12-07. **Purpose:** paste this file (or attach it) at the start of a new chat so the work can continue without re-explaining. It carries the facts, decisions and open items from both chats. It is a summary, not a verbatim transcript.

## 1. Ready-to-paste opening message

> I am continuing a previous chat about my BITS Pilani WILP Conversational AI mock assignment (Expense Claim Assistant, repo `snallamu/ConvoAI_Assignment1`). The attached `RESTORE_CHAT_CONTEXT.md` has the background, decisions and open items. The submission folder is `e:\My Apps\ConvoAI` (numbered folders 01 to 08). Treat the file as the starting context, re-check anything marked "verify" before relying on it, and give me only the files that changed (deltas), not the whole folder. My next request is: ___

## 2. The assignment and the inputs

- **Course / project:** S1-26_AIMLCZG521 Conversational AI, Assignment 1 Phase I, Appendix A project #21 "Expense claim assistant".
- **Repo:** https://github.com/snallamu/ConvoAI_Assignment1 (single folder `expense_assistant/`). First chat inspected head commit `fe03ff9` "Add evidence" and counted five commits by one account. The current `04_Testing_and_Evaluation/evidence/commit_history.txt` lists **four** commits (`611f121`, `9c07880`, `006a533`, `e575d8b`, all by `snallamu`/`Snallamu`, 2026-12-06). **Verify** which is current.
- **No assignment brief (PDF/Word) was attached.** The deliverables were inferred from the repo's own docs. If the real brief differs, the folder list needs adjusting.
- **Working folder (second chat):** `e:\My Apps\ConvoAI` on Windows. It is **not a git repository**, so no commits have been made from here. Python on the machine is 3.14.6; `pytest` is not installed in it.

## 3. Team and module split (names now applied in the documents)

| Member | Reg. No. | Email | Module | Owns |
|---|---|---|---|---|
| Bharat M | 2025aa05641 | 2025aa05641@wilp.bits-pilani.ac.in | M1 NLU | `nlu.py`, `scripts/evaluate.py`, `data/eval_set.json`, `tests/test_nlu.py` |
| Rajeshkumar Pudi | 2025aa05763 | 2025aa05763@wilp.bits-pilani.ac.in | M2 Policy | `policy_retriever.py`, `rules.py`, `data/policy.json` |
| Saravanan Nallamuthu | 2025ab05285 | 2025ab05285@wilp.bits-pilani.ac.in | M3 Dialogue (repo owner) | `state.py`, `dialogue.py`, `tests/test_scenarios.py` |
| Sweta Gaur | 2025aa05644 | 2025aa05644@wilp.bits-pilani.ac.in | M4 Integration | `claims.py`, `api.py`, `cli.py`, `config.py`, `factory.py`, `app/static/*` (Vue 3), `tests/conftest.py`, `tests/test_edge_cases.py`, `tests/test_api.py`, `scripts/run_transcripts.py` |

The original repo README spelled the names "Bharat Munniasamy", "Rakeshkumar Pudi" and "Swetha Guar"; the spellings above are the ones the user typed. **Verify** against official records.

**Where names were added in the second chat:** `scripts/build_design_doc.py` (team line and module table) and the regenerated design PDF; `ARCHITECTURE.md` (new Owner column); `REPORT_OUTLINE.md` (cover line); `VIDEO_SCRIPT.md` (Who column); `SOURCE_CODE_WALKTHROUGH.md` (full names); flow-chart caption. **Not changed:** the module diagrams (`diagrams/*.png/.svg`) still say M1 to M4 only, because redrawing needs Graphviz; `gen_dot.py` legend likewise.

## 4. What was produced, in order

### First chat (2026-12-06)
| # | User request | What was done | Output |
|---|---|---|---|
| 1 | Split modules for 4 members; one folder per deliverable | Cloned repo, restructured into numbered folders, filled names and reg. nos., re-ran tests | `ConvoAI_Assignment1_Submission/` and `.zip` (now the folder `e:\My Apps\ConvoAI`) |
| 2 | How to restructure the repo and push | Branch + `git mv` + PR steps | Instructions only |
| 3 | Delete the repo and start over? | Advised against; offered rename or fresh-repo steps | Instructions only |
| 4 | Screenshot of git errors | `origin` still pointed at the placeholder; fix with `git remote set-url` then `git push -u origin main` | Instructions only. **Outcome unknown** |
| 5 | MD file for the overall assignment | Full overview | `README.md` (was `ASSIGNMENT_README.md`) |
| 6 | Restore file and architecture delta | Read all modules, wrote the delta | `RESTORE_CHAT_CONTEXT.md`; `ARCHITECTURE_DETAILED.md` was **not** found in the folder (see open items) |

### Second chat (2026-12-07)
| # | User request | What was done | Output (all under `e:\My Apps\ConvoAI`) |
|---|---|---|---|
| 7 | Restore the chat; explain each source file and the flow | Read every app file, ran `nlu.parse` on three examples | `02_Architecture_and_Design/SOURCE_CODE_WALKTHROUGH.md` |
| 8 | Same, as PDF with flow | 5 vector diagrams (request flow, intent order, slot filling, stage state machine, UC1 sequence) | `02_Architecture_and_Design/Source_Code_Walkthrough.pdf` (11 pages) |
| 9 | PDF for problem and use cases | Landscape, objectives, requirements, use-case diagram, UC1-UC7 table | `01_Problem_and_Use_Cases/Problem_and_Use_Cases.pdf` (2 pages) |
| 10 | Delta only | Listed files by timestamp (no git) | Reply only |
| 11 | Business-flow chart and source-code call chart including Vue | Swim-lane business flow (A file claim, B policy question, C status) and four-column code call flow | `02_Architecture_and_Design/Flowcharts_Business_and_Code.pdf`, `Flowchart_1_Business_Flow.png`, `Flowchart_2_Code_Call_Flow.png` |
| 12 | Transcripts, report, contribution matrix PDFs; names in all docs; commit plan | See below | `05_Conversation_Transcripts/Conversation_Transcripts.pdf` (6 pp), `06_Technical_Report/Technical_Report.pdf` (15 pp), `07_Contribution_Matrix/Contribution_Matrix.pdf` (4 pp), `07_Contribution_Matrix/COMMIT_PLAN.md`; name updates (section 3); regenerated `Design_Document_Expense_Claim_Assistant.pdf` |
| 13 | PDFs for the recently changed MD files | Own Markdown-to-PDF converter | `02_.../ARCHITECTURE.pdf`, `06_.../REPORT_OUTLINE.pdf`, `08_.../VIDEO_SCRIPT.pdf`, `07_.../COMMIT_PLAN.pdf`, `README.pdf` (root). The walkthrough already had its PDF |
| 14 | Update this restore file | This rewrite | `RESTORE_CHAT_CONTEXT.md` |

**README layout line** was updated to list the new files. The README, `ARCHITECTURE.pdf` and the other PDFs are generated from the Markdown, so **regenerate a PDF after editing its Markdown**.

### Current package layout
```
e:\My Apps\ConvoAI\
├── README.md  README.pdf  RESTORE_CHAT_CONTEXT.md
├── 01_Problem_and_Use_Cases/        USE_CASES.md, Problem_and_Use_Cases.pdf
├── 02_Architecture_and_Design/      ARCHITECTURE.md/.pdf, Design_Document_Expense_Claim_Assistant.pdf,
│                                    SOURCE_CODE_WALKTHROUGH.md, Source_Code_Walkthrough.pdf,
│                                    Flowcharts_Business_and_Code.pdf, Flowchart_1_*.png, Flowchart_2_*.png, diagrams/
├── 03_Source_Code/                  app/ (incl. app/static Vue 3), data/, scripts/, tests/, requirements.txt, setup scripts, docs/.gitkeep
├── 04_Testing_and_Evaluation/       metrics.json, evidence/ (commit_history, environment, junit, test_results, versions)
├── 05_Conversation_Transcripts/     transcripts.md, Conversation_Transcripts.pdf
├── 06_Technical_Report/             Technical_Report.pdf, REPORT_OUTLINE.md/.pdf
├── 07_Contribution_Matrix/          CONTRIBUTION_MATRIX.md, Contribution_Matrix.pdf, COMMIT_PLAN.md/.pdf
└── 08_Video_Plan_and_Links/         VIDEO_SCRIPT.md/.pdf, VIDEO_LINK.md   (video file itself excluded)
```
Tests live inside `03_Source_Code/` so `pytest` runs there. Scripts write to `docs/` relative to the working directory. `scripts/build_design_doc.py` expects `docs/diagrams/` (the diagrams now live in `02_Architecture_and_Design/diagrams/`); to regenerate the design PDF, run it in a copy that has `docs/diagrams/`.

## 5. Verified facts

- **Tests:** re-run 2026-12-07 in a clean virtual environment (copy of `03_Source_Code`, fastapi 0.115.0, uvicorn 0.30.6, pydantic 2.14.4, pytest 9.2.0, httpx 0.29.0): **28 passed** in about 3.6 s (41 deprecation warnings from FastAPI/asyncio). Counts: test_nlu 3, test_scenarios 9, test_edge_cases 14, test_api 2.
- **Evaluation:** `scripts.evaluate` gives intent accuracy 1.0 (n=31), slot accuracy 1.0 (n=24), task completion 1.0 (5 flows), average turns 3.0. Regenerated `metrics.json` and `transcripts.md` are **identical** to the committed copies. The sets are team-written, so the results are optimistic.
- **Latency (new):** 100 fresh sessions x the 3-turn UC1 flow = 300 `handle()` calls, run twice on Windows 10 / Python 3.14.6: mean 6.49 and 6.59 ms, p95 20.1 and 20.6 ms, max about 44 ms. This is 300 calls, not the template's 100 single calls. Not measured on Prayogshala.
- **Environment evidence:** laptop run shows Python 3.14.3, pytest 9.2.0 (`evidence/versions.txt`); template asks for Python 3.12.x and pytest 8.x.
- **Code size:** 10 app modules, 872 lines of Python in `app/`; static UI 182 lines.
- **Policy:** meals 50 per meal (receipt over 25), transport 100 (receipt always), lodging 250 per night, flights 800 (pre-approval over limit), supplies 200 per claim; 30-day submission window; missing-receipt claims held up to 14 days; payment within 10 business days.
- **Defects reproduced again on 2026-12-07 (report labels D1-D4):** D1 "I said $58 but actually it's $45" gives amount 58; D2 substring scoring ("how do I escape this" gets policy score 1 from "cap"); D3 "What is the limit for that?" with no context returns section 3.1 Approval routing; D4 over-limit flight shows "Eligible without approval: CAD 800.00" beside the pre-approval message.

## 6. Findings and flags

1. **Python version:** evidence is 3.14.x; template wants 3.12.x. Re-run on Prayogshala or keep 3.14.x and say so (the report's reproducibility block says so).
2. **Commit history does not meet the template:** needs at least 5 meaningful commits per member plus a reviewed PR; the history has 4 or 5 commits from one account. `COMMIT_PLAN.md` is the proposed fix (not executed).
3. **Video plan totals 18 minutes** (target 12-20); `VIDEO_SCRIPT.md` says to trim.
4. **Latency:** now measured (section 5); Prayogshala re-measure optional.
5. **Defects D1-D4** are documented in the report as known limitations, not fixed.
6. **Mermaid diagrams** in `ARCHITECTURE.md` and `README.md` were never rendered by the tools; in the PDFs they are replaced by the existing `component_diagram.png`.
7. **Technical report placeholders** (must be filled by the team): Prayogshala screenshots (4 module placeholders and a "Shot: to add" column in the test table), Stream URL, GitHub tag `assignment-1`, exact course-material references.
8. **AI-assistance disclosure** in the report uses the template wording plus "Team to confirm"; it is only valid if every member really reviewed and can explain their module.
9. **Commit/PR links** in `Contribution_Matrix.pdf` and `CONTRIBUTION_MATRIX.md` are empty on purpose (`[add PR / commit URL after merge]`).
10. **`tests/test_policy.py` does not exist.** M2 has no tests; `COMMIT_PLAN.md` section 6 lists suggested cases for Rajeshkumar to write.

## 7. Git guidance given

- Restructure on a branch with `git mv`, run `pytest` (expect 28 passed), commit, push, open a PR, have a teammate merge.
- Each member uses their own account and `git config user.email`; no back-dating, no `--author` for others; merge commits (not squash); every PR reviewed by another member. Saravanan (owner) adds collaborators and tags `assignment-1`.
- **Plan in `COMMIT_PLAN.md` (assumes a new or empty repo, e.g. `ConvoAI_Assignment1_Submission`):** bootstrap by Saravanan, then 15 PRs in dependency order (config/claims, policy, NLU, state, dialogue, interfaces and UI, tests, scenarios, evaluation, transcripts, problem doc, architecture doc, report, contribution matrix, video script). Planned commits: Bharat 7, Rajeshkumar 8, Saravanan 7, Sweta 11. If the existing repo (`expense_assistant/`) is kept, restructure in one PR first and use the plan for follow-up commits.
- Last known problem from chat 1: `git remote add origin` used the placeholder URL. Fix: `git remote set-url origin https://github.com/snallamu/ConvoAI_Assignment1_Submission.git`, check `git remote -v`, make sure the GitHub repo exists and is empty, then `git push -u origin main`. **Outcome unknown.**
- After merging: regenerate `evidence/commit_history.txt` with `git log --pretty=format:'%h | %an | %ad | %s' --date=short`, check `git shortlog -sne --no-merges`, paste PR links into the matrix, tag the snapshot.

## 8. Open items

- [ ] Resolve the push and decide: restructure the existing repo, or use the new submission repo (section 7)
- [ ] Execute `COMMIT_PLAN.md`: per-member commits and reviewed PRs; paste links into `CONTRIBUTION_MATRIX.md` and regenerate `Contribution_Matrix.pdf`
- [ ] Rajeshkumar: write `tests/test_policy.py` (suggested cases in the plan)
- [ ] Prayogshala screenshots (hostname and date visible); decide Python version statement; optionally re-measure latency there
- [ ] Insert screenshots in `Technical_Report.pdf` (the build script is not in the project; ask for a rebuild) and fill Stream URL, repo tag and references
- [ ] Team to confirm the AI-assistance disclosure
- [ ] Record the video, upload to Stream, paste the URL in `VIDEO_LINK.md`, test permissions from another account; trim to 12-20 minutes
- [ ] Decide whether to fix defects D1-D4 before the demo (add tests) or keep them as listed limitations
- [ ] Optional: add owner names to the module diagrams (needs Graphviz); `ARCHITECTURE_DETAILED.md` from chat 1 is not in the folder, so `SOURCE_CODE_WALKTHROUGH.md` stands in for it
- [ ] Verify name spellings against official records

## 9. Working preferences seen in these chats

- Wants **only the changed or new files** (deltas), not the whole folder, when updating.
- Wants documents as Markdown **and** PDF, with flow charts and diagrams for explanations.
- Wants code and package contents **validated before delivery** (tests re-run, regenerated outputs compared) and numbers shown **step by step**.
- Wants unsupported claims flagged: findings are tagged verified versus from-code; placeholders are marked, never filled with invented links or results.

## 10. Practical notes for the next chat

- The scripts that built the PDFs (walkthrough, use cases, flow charts, transcripts, matrix, report, Markdown converter) lived in a temporary scratch folder and are **not part of the project**; ask for them to be re-created or copied into `03_Source_Code/scripts/` if edits are needed.
- To run tests here: create a virtual environment outside the project, `pip install -r requirements.txt`, run from a copy of `03_Source_Code` so `sessions/`, `claims.db` and `__pycache__` do not land in the submission folder.
- Do not kill all Python processes to stop a runaway script; stop only the specific task.

## 11. Likely next requests

Insert screenshots and rebuild the report; fill commit/PR links; write `test_policy.py`; fix D1-D4 with tests; slide or video talking points per member; a Phase II design note; add the new files to the repo through the commit plan.
