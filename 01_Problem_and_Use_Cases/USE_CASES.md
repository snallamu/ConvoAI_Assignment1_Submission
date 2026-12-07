# D1 - Problem definition and use cases

**Title:** Expense Claim Assistant  **Domain:** Finance / corporate expense management
**Problem:** Employees abandon or mis-file claims because policy rules (limits, receipt rules, 30-day window) are hard to find and forms are tedious; finance teams then reject or chase incomplete claims.
**Target users:** Employees filing business-expense claims. **Boundaries:** mock policy, synthetic claims, 5 categories, CAD only, no real payments.
**Measurable objectives:** O1 intent accuracy >= 90% on the labelled set; O2 slot accuracy >= 90%; O3 task completion >= 90% on scripted flows; O4 100% of over-limit / missing-receipt / expired claims flagged correctly; O5 every policy answer carries a citation; O6 <= 6 turns for a standard claim.
**Functional requirements:** FR1 multi-turn slot filling; FR2 ask for missing fields; FR3 apply corrections and re-evaluate; FR4 policy Q&A with citation; FR5 flag missing documentation; FR6 submit & return reference; FR7 status lookup; FR8 validate/handle invalid input.

| # | Scenario | Example input | Expected behaviour | Success criterion |
|---|---|---|---|---|
| UC1 | Complete claim, context carried | "I spent $42 on lunch yesterday" -> "yes" -> "yes" | Extracts category/amount/date, asks receipt, summarises, submits | Claim ID returned; stored status Ready; <= 3 turns |
| UC2 | Missing information | "I want to claim a taxi" -> "$35" -> "2026-12-01" -> "no receipt" | Asks amount, date, receipt in order; flags missing receipt | Each question asked once; status On hold - missing receipt |
| UC3 | User correction | "dinner $58 ..." -> "actually it was 45" | Reports old -> new value and re-applies policy | Status flips Pending approval -> Ready; stored amount 45 |
| UC4 | Policy Q&A + follow-up | "What is the hotel limit?" -> "do I need a receipt for that?" | Cited answers; "that" resolved to lodging | Contains CAD 250 and [Policy 2.3]; follow-up cites a receipt rule |
| UC5 | Over-limit routing | "flight $950 on 2026-11-20, I have the receipt" | All slots in one turn; pre-approval flag | Status Pending manager approval |
| UC6 | Interruption and resume | "claim a taxi" -> "what's the limit for that?" -> "$80" | Answers, then resumes the pending question; slots preserved | limit 100 shown; next pending slot = date |
| UC7 | Status lookup | "status of CLM-1002" | Returns status + note from back-end | Matches seeded record |
