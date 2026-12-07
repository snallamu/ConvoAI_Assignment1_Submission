# Chat restore file - ConvoAI Assignment 1 (Expense Claim Assistant)

**Chat date:** 2026-12-06. **Purpose:** paste this file (or attach it) at the start of a new chat so the work can continue without re-explaining. It carries the facts, decisions and open items from this chat. It is a summary, not a verbatim transcript, and it cannot bring back files that lived only in the previous chat's sandbox (see section 4).

## 1. Ready-to-paste opening message

> I am continuing a previous chat about my BITS Pilani WILP Conversational AI mock assignment (Expense Claim Assistant, repo `snallamu/ConvoAI_Assignment1`). The attached `RESTORE_CHAT_CONTEXT.md` has the background, decisions and open items. Treat it as the starting context, re-check anything marked "verify" before relying on it, and give me only the files that changed (deltas), not the whole folder. My next request is: ___

## 2. The assignment and the inputs

- **Course / project:** S1-26_AIMLCZG521 Conversational AI, Assignment 1 Phase I, Appendix A project #21 "Expense claim assistant".
- **Repo:** https://github.com/snallamu/ConvoAI_Assignment1 (single folder `expense_assistant/`). Head commit inspected: `fe03ff9` "Add evidence". Five commits in total, all by one account.
- **How it was read:** GitHub's web page blocked automated fetching, so the repo was cloned with `git` in the sandbox.
- **No assignment brief (PDF/Word) was attached.** The deliverables were inferred from the repo's own docs (`REPORT_TEMPLATE.md`, `CONTRIBUTION_MATRIX.md`, `VIDEO_SCRIPT.md`, `USE_CASES.md`). If the real brief differs, the folder list below needs adjusting.

## 3. Team and module split

| Member | Reg. No. | Email | Module | Owns |
|---|---|---|---|---|
| Bharat M | 2025aa05641 | 2025aa05641@wilp.bits-pilani.ac.in | M1 NLU | `nlu.py`, `scripts/evaluate.py`, `data/eval_set.json`, `tests/test_nlu.py` |
| Rajeshkumar Pudi | 2025aa05763 | 2025aa05763@wilp.bits-pilani.ac.in | M2 Policy | `policy_retriever.py`, `rules.py`, `data/policy.json` |
| Saravanan Nallamuthu | 2025ab05285 | 2025ab05285@wilp.bits-pilani.ac.in | M3 Dialogue | `state.py`, `dialogue.py`, `tests/test_scenarios.py` |
| Sweta Gaur | 2025aa05644 | 2025aa05644@wilp.bits-pilani.ac.in | M4 Integration | `claims.py`, `api.py`, `cli.py`, `config.py`, `factory.py`, `static/*`, `tests/test_edge_cases.py`, `tests/test_api.py`, `scripts/run_transcripts.py` |

The repo README already had this split. It spelled the names "Bharat Munniasamy", "Rakeshkumar Pudi" and "Swetha Guar"; the spellings above are the ones the user typed. **Verify** against official records.

## 4. What was produced, in order

| # | User request | What was done | Output |
|---|---|---|---|
| 1 | Split modules for 4 members; give an MD file; one folder per deliverable (no meeting videos) | Cloned repo, read all source and docs, restructured into numbered folders, filled names and reg. nos., re-ran tests | `ConvoAI_Assignment1_Submission/` and `.zip` |
| 2 | How to restructure the existing repo folders and push to GitHub | Gave branch + `git mv` + PR steps; explained per-member branches and PRs | Instructions only |
| 3 | Can I delete the repo and start over? | Advised against (loses history, links, commit counts); offered rename or fresh-repo steps | Instructions only |
| 4 | Screenshot of git errors | Diagnosed: `origin` still pointed at the placeholder `<owner>/<new-repo>`; fix is `git remote set-url origin <real URL>` then `git push -u origin main`; the stray `/` in the earlier command caused the refspec error | Instructions only. **Outcome unknown** |
| 5 | MD file for the overall assignment | Rewrote `ASSIGNMENT_README.md` as a full overview and rebuilt the zip | `ASSIGNMENT_README.md` |
| 6 | This restore file and a detailed architecture delta | Read every source module, ran numeric checks, wrote the delta | `RESTORE_CHAT_CONTEXT.md`, `ARCHITECTURE_DETAILED.md` |

**Files that existed only in the previous chat's sandbox:** the zip and the numbered folders. If they are not in your downloads, say so and ask for them to be rebuilt; the repo itself can always be re-cloned.

### Submission package layout (as delivered)
```
ConvoAI_Assignment1_Submission/
├── ASSIGNMENT_README.md
├── 01_Problem_and_Use_Cases/        USE_CASES.md
├── 02_Architecture_and_Design/      ARCHITECTURE.md, design PDF, diagrams/   (+ ARCHITECTURE_DETAILED.md to be added)
├── 03_Source_Code/                  app/, data/, scripts/, tests/, requirements.txt, setup scripts, docs/.gitkeep
├── 04_Testing_and_Evaluation/       metrics.json, evidence/
├── 05_Conversation_Transcripts/     transcripts.md
├── 06_Technical_Report/             REPORT_OUTLINE.md  (final PDF still to be written)
├── 07_Contribution_Matrix/          CONTRIBUTION_MATRIX.md
└── 08_Video_Plan_and_Links/         VIDEO_SCRIPT.md, VIDEO_LINK.md   (video file itself excluded)
```
Tests live inside `03_Source_Code/` so `pytest` runs there. Scripts write to `docs/` relative to the working directory, hence the `docs/.gitkeep`. `scripts/build_design_doc.py` expects `docs/diagrams/`, which was moved, so regenerating the design PDF needs its two paths edited (the existing PDF is unaffected).

## 5. Verified facts

- 28 tests passed in the new layout (`EXPENSE_TODAY=2026-12-04 python -m pytest -q`).
- `scripts.evaluate`: intent accuracy 1.0 (n=31), slot accuracy 1.0 (n=24), task completion 1.0, average turns 3.0. These come from a team-written dev set, so they are optimistic.
- Regenerated `transcripts.md` and `metrics.json` matched the committed copies.
- 10 app modules, 872 lines of Python in `app/`.
- Policy: meals 50 per meal (receipt over 25), transport 100 (receipt always), lodging 250 per night, flights 800 (pre-approval over limit), supplies 200 per claim; 30-day submission window; missing-receipt claims held up to 14 days.

## 6. Findings and flags already raised

1. **Python version mismatch:** `evidence/environment.txt` says Python 3.14.3; the report template's reproducibility block says 3.12.x. Re-run on 3.12 or report 3.14.3.
2. **Commit history does not meet the template:** needs at least 5 meaningful commits per member plus a reviewed PR; the repo has 5 commits from one account.
3. **Video plan totals 18 minutes** (target 12-20). Trim if needed.
4. **Latency not measured:** 100 repeated `handle()` calls, mean and p95, is required and missing.
5. **Code weaknesses found by running it:** two `$` amounts in one message take the first ("I said $58 but actually it's $45" gives 58); intent scoring uses substring matching (`cap` matches inside "escape"); "What is the limit for that?" without context retrieves 3.1 Approval routing; flights over limit show an "eligible 800" line next to a pre-approval message. Details are in `ARCHITECTURE_DETAILED.md` section 13.
6. **Not rendered:** the Mermaid diagrams in the new architecture file were not rendered. Check them in GitHub preview.

## 7. Git guidance given

- Restructure on a branch with `git mv`, run `pytest` (expect 28 passed), commit, push, open a PR, have a teammate merge.
- Each member works on their own branch (`m1-nlu`, `m2-policy`, `m3-dialogue`, `m4-integration`), commits in small steps with their own `git config user.email`, and opens a PR reviewed by someone else. Saravanan (repo owner) must add the others as collaborators.
- Tag the snapshot: `git tag assignment-1 && git push origin assignment-1`.
- Do not force-push `main`. Renaming a repo is safer than deleting and recreating it.
- Last known problem: `git remote add origin` was run with the placeholder URL. Fix: `git remote set-url origin https://github.com/snallamu/ConvoAI_Assignment1_Submission.git`, confirm with `git remote -v`, make sure the GitHub repo exists and is empty, then `git push -u origin main`.

## 8. Open items

- [ ] Resolve the push (section 7) and decide: restructure the existing repo, or use the new `ConvoAI_Assignment1_Submission` repo
- [ ] Add `ARCHITECTURE_DETAILED.md` to `02_Architecture_and_Design/`
- [ ] Per-member commits and PRs; paste links into the contribution matrix
- [ ] Prayogshala screenshots (hostname and date visible); resolve the Python version; measure latency
- [ ] Write the final report PDF into `06_Technical_Report/` (15 sections, AI-assistance disclosure, references)
- [ ] Record the video, upload to Stream, paste the URL in `VIDEO_LINK.md`, test permissions from another account
- [ ] Decide whether to fix the code weaknesses (section 6, item 5) before the demo, or list them as known limitations

## 9. Working preferences seen in this chat

- Wants **only the changed or new files** (deltas), not the whole folder, when updating.
- Wants Markdown files for documents.
- Wants code and package contents **validated before delivery** (tests were re-run) and numbers shown **step by step** (the TF-IDF and rules examples show each calculation).
- Wants unsupported claims flagged: findings are tagged verified versus from-code.

## 10. Likely next requests

Final report draft; contribution-matrix completion; fixes for the weaknesses above with tests; latency measurement script; slide or video talking points per member; a Phase II design note.
