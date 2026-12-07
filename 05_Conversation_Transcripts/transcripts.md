# Conversation transcripts (auto-generated)

Pinned date: 2026-12-04


## UC1 - Complete claim with context carried across turns
```
USER: 'I spent $42 on lunch yesterday'
BOT [submit_claim/collecting]: A receipt is required for this meals expense. Do you have it? (yes/no)

USER: 'yes'
BOT [provide_info/confirming]: Here's your claim summary:
  Category : Meals
  Amount   : CAD 42.00
  Date     : 2026-12-03
  Receipt  : Provided
  Policy   : Ready for processing
Submit this claim? Say "yes" to submit, or tell me what to change (e.g. "actually it was $45").

USER: 'yes'
BOT [confirm/done]: Claim submitted! Reference: CLM-1004
  Status: Ready for processing
  Next step: Payment within 10 business days after processing.
You can ask me "status of CLM-1004" any time.

```

## UC2 - Missing information is requested slot by slot
```
USER: 'I want to claim a taxi'
BOT [submit_claim/collecting]: How much was it (in CAD)?

USER: '$35'
BOT [provide_info/collecting]: What was the expense date? (e.g. 2026-12-01, "yesterday", "3 days ago")

USER: '2026-12-01'
BOT [provide_info/collecting]: A receipt is required for this ground transport expense. Do you have it? (yes/no)

USER: 'no receipt'
BOT [provide_info/confirming]: Here's your claim summary:
  Category : Ground transport
  Amount   : CAD 35.00
  Date     : 2026-12-01
  Receipt  : Not provided
  Policy   : On hold - missing receipt
  - A receipt is required for this expense but none was provided; the claim will be held up to 14 days. (Policy 1.2)
Submit this claim? Say "yes" to submit, or tell me what to change (e.g. "actually it was $45").

USER: 'yes'
BOT [confirm/done]: Claim submitted! Reference: CLM-1004
  Status: On hold - missing receipt
  Next step: Upload the receipt within 14 days or the claim will be rejected.
You can ask me "status of CLM-1004" any time.

```

## UC3 - User correction recalculates the policy result
```
USER: 'I had dinner for $58 on 2026-12-02 and I have the receipt'
BOT [provide_info/confirming]: Here's your claim summary:
  Category : Meals
  Amount   : CAD 58.00
  Date     : 2026-12-02
  Receipt  : Provided
  Policy   : Pending manager approval
  - 58.00 exceeds the CAD 50 per meal limit; only 50.00 is eligible without approval. (Policy 2.1)
  Eligible without approval: CAD 50.00
Submit this claim? Say "yes" to submit, or tell me what to change (e.g. "actually it was $45").

USER: 'actually it was 45'
BOT [correction/confirming]: Updated amount: CAD 58.00 -> CAD 45.00.
Here's your claim summary:
  Category : Meals
  Amount   : CAD 45.00
  Date     : 2026-12-02
  Receipt  : Provided
  Policy   : Ready for processing
Submit this claim? Say "yes" to submit, or tell me what to change (e.g. "actually it was $45").

USER: 'yes'
BOT [confirm/done]: Claim submitted! Reference: CLM-1004
  Status: Ready for processing
  Next step: Payment within 10 business days after processing.
You can ask me "status of CLM-1004" any time.

```

## UC4 - Policy question with citation and context follow-up
```
USER: 'What is the hotel limit?'
BOT [policy_question/idle]: Hotel lodging is reimbursable up to CAD 250 per night. An itemized invoice is always required. Incidentals such as minibar charges are excluded. [Policy 2.3 - Lodging]

USER: 'and do I need a receipt for that?'
BOT [policy_question/idle]: A receipt is required for any expense over CAD 25. Taxi, lodging, flight and office-supply expenses always require a receipt regardless of amount. A claim with a missing receipt is held for up to 14 days pending documentation. [Policy 1.2 - Receipts]

USER: 'How long until I get paid?'
BOT [policy_question/idle]: Approved claims are paid within 10 business days by direct deposit. [Policy 3.2 - Payment timeline]

```

## UC5 - Over-limit flight routed for approval (one-shot extraction)
```
USER: 'I bought a flight for $950 on 2026-11-20, I have the receipt'
BOT [submit_claim/confirming]: Here's your claim summary:
  Category : Flights
  Amount   : CAD 950.00
  Date     : 2026-11-20
  Receipt  : Provided
  Policy   : Pending manager approval
  - Flights over CAD 800 need manager pre-approval. (Policy 2.4)
  Eligible without approval: CAD 800.00
Submit this claim? Say "yes" to submit, or tell me what to change (e.g. "actually it was $45").

USER: 'yes'
BOT [confirm/done]: Claim submitted! Reference: CLM-1004
  Status: Pending manager approval
  Next step: Your manager will be notified to approve the amount above the limit.
You can ask me "status of CLM-1004" any time.

```

## UC6 - Policy question in the middle of a claim, then resume
```
USER: 'claim a taxi ride'
BOT [submit_claim/collecting]: How much was it (in CAD)?

USER: "what's the limit for that?"
BOT [policy_question/collecting]: Taxi and rideshare trips are reimbursable up to CAD 100 per trip for business travel. A receipt is always required. Personal rides are not eligible. [Policy 2.2 - Ground transport]
Amounts above a category limit require manager approval before payment. Only the amount up to the limit is eligible without approval. [Policy 3.1 - Approval routing]

Back to your claim: How much was it (in CAD)?

USER: '$80'
BOT [provide_info/collecting]: What was the expense date? (e.g. 2026-12-01, "yesterday", "3 days ago")

USER: 'yesterday'
BOT [provide_info/collecting]: A receipt is required for this ground transport expense. Do you have it? (yes/no)

USER: 'yes I have it'
BOT [provide_info/confirming]: Here's your claim summary:
  Category : Ground transport
  Amount   : CAD 80.00
  Date     : 2026-12-03
  Receipt  : Provided
  Policy   : Ready for processing
Submit this claim? Say "yes" to submit, or tell me what to change (e.g. "actually it was $45").

USER: 'yes'
BOT [confirm/done]: Claim submitted! Reference: CLM-1004
  Status: Ready for processing
  Next step: Payment within 10 business days after processing.
You can ask me "status of CLM-1004" any time.

USER: 'yes'
BOT [confirm/done]: There's nothing to confirm yet. Tell me what you'd like to claim.

USER: 'status of CLM-1004'
BOT [check_status/done]: CLM-1004: Ground transport, CAD 80.00 (expense date 2026-12-03).
  Status: Ready for processing
  Note: Payment within 10 business days after processing.

```

## UC7 - Claim status lookup
```
USER: 'status of CLM-1002'
BOT [check_status/idle]: CLM-1002: Lodging, CAD 310.00 (expense date 2026-11-25).
  Status: Pending manager approval
  Note: Amount exceeds the CAD 250 per-night limit.

USER: 'where is CLM-1003'
BOT [check_status/idle]: CLM-1003: Ground transport, CAD 62.00 (expense date 2026-11-28).
  Status: On hold - missing receipt
  Note: Upload the receipt within 14 days.

```

## NEG1 - Edge/invalid input
```
USER: '-20 for lunch'
BOT [provide_info/collecting]: The amount must be greater than zero.
How much was it (in CAD)?

```

## NEG2 - Edge/invalid input
```
USER: '$0 lunch'
BOT [provide_info/collecting]: The amount must be greater than zero.
How much was it (in CAD)?

```

## NEG3 - Edge/invalid input
```
USER: 'I spent $50 on lunch on 2027-01-10'
BOT [submit_claim/collecting]: 2027-01-10 is in the future - the expense date can't be later than today (2026-12-04).
What was the expense date? (e.g. 2026-12-01, "yesterday", "3 days ago")

```

## NEG4 - Edge/invalid input
```
USER: 'lunch $30 on 2026-09-01'
BOT [provide_info/collecting]: Heads-up: 2026-09-01 is 94 days ago, outside the 30-day submission window (Policy 1.1).
A receipt is required for this meals expense. Do you have it? (yes/no)

```

## NEG5 - Edge/invalid input
```
USER: '$1,000,000 taxi'
BOT [provide_info/collecting]: CAD 1,000,000.00 is above the CAD 10,000 maximum I can process; please check the amount.
How much was it (in CAD)?

```

## NEG6 - Edge/invalid input
```
USER: 'status of CLM-9999'
BOT [check_status/idle]: I couldn't find a claim with reference CLM-9999. Please check the number.

```

## NEG7 - Edge/invalid input
```
USER: 'tell me a joke'
BOT [out_of_scope/idle]: I can only help with expense claims, policy questions and claim status. Type "help" to see examples.

```

## NEG8 - Edge/invalid input
```
USER: '   '
BOT [empty/idle]: Please type a message - for example "I want to claim a taxi". Type "help" for options.

```

## NEG9 - Edge/invalid input
```
USER: 'my claim for 31 feb 2026 $20 lunch'
BOT [submit_claim/collecting]: I couldn't read the date "31 feb 2026". Please use a format like 2026-12-01 or "yesterday".
What was the expense date? (e.g. 2026-12-01, "yesterday", "3 days ago")

```

## NEG10 - Unrecognised replies while a slot is pending, then cancel
```
USER: 'I want to claim a taxi'
BOT [submit_claim/collecting]: How much was it (in CAD)?

USER: 'blah'
BOT [out_of_scope/collecting]: Sorry, I didn't catch that. How much was it (in CAD)?

USER: 'what??'
BOT [out_of_scope/collecting]: Sorry, I didn't catch that. How much was it (in CAD)?

USER: 'asdf'
BOT [out_of_scope/collecting]: I'm having trouble understanding. Type "cancel" to stop this claim, or "help" to see what I can do.
How much was it (in CAD)?

USER: 'cancel'
BOT [cancel/idle]: Okay, I've cancelled the current claim. Nothing was submitted.

```