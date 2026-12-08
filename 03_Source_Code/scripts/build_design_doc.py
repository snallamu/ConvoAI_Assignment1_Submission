from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, NextPageTemplate, PageBreak, Paragraph, Spacer,
                                Table, TableStyle, ListFlowable, ListItem, Image, KeepTogether)
from PIL import Image as PILImage

D = "docs/diagrams/"
OUT = "docs/Design_Document_Expense_Claim_Assistant.pdf"
ss = getSampleStyleSheet()
INK = colors.HexColor("#1D2433"); BRAND = colors.HexColor("#2F5BEA"); LINE = colors.HexColor("#C9CEE0"); HEAD = colors.HexColor("#EEF1F8")
mk = lambda n, parent, **kw: ParagraphStyle(n, parent=ss[parent], **kw)
T = mk("T", "Title", fontSize=24, leading=28, textColor=INK, alignment=0, spaceAfter=6)
SUB = mk("Sub", "Normal", fontSize=11, textColor=colors.HexColor("#6B7488"), spaceAfter=6)
H1 = mk("H1", "Heading1", fontSize=16, leading=20, textColor=BRAND, spaceBefore=14, spaceAfter=6)
H2 = mk("H2", "Heading2", fontSize=12.5, leading=16, textColor=INK, spaceBefore=10, spaceAfter=4)
B = mk("B", "BodyText", fontSize=10, leading=14.5, textColor=INK, spaceAfter=5)
CAP = mk("Cap", "Normal", fontSize=8.5, leading=11, textColor=colors.HexColor("#6B7488"), alignment=1, spaceAfter=8)
CELL = mk("Cell", "BodyText", fontSize=8.8, leading=12, spaceAfter=0)
CELLH = ParagraphStyle("CellH", parent=CELL, fontName="Helvetica-Bold")
c = lambda t: f'<font face="Courier" size="8.8">{t}</font>'
p = lambda t: Paragraph(t, B)

def bl(items, ordered=False):
    return ListFlowable([ListItem(Paragraph(i, B), leftIndent=14) for i in items], bulletType="1" if ordered else "bullet",
                        start=1 if ordered else None, leftIndent=16, bulletFontSize=9)

def tbl(rows, widths):
    data = [[Paragraph(x, CELLH if r == 0 else CELL) for x in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), HEAD), ("GRID", (0, 0), (-1, -1), 0.5, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return [t, Spacer(1, 8)]

def img(name, max_w, max_h, caption):
    w, h = PILImage.open(D + name).size
    s = min(max_w * inch / w, max_h * inch / h)
    return [Image(D + name, width=w * s, height=h * s), Paragraph(caption, CAP)]

PW, PH = letter
def footer(cv, doc):
    cv.saveState(); cv.setFont("Helvetica", 8); cv.setFillColor(colors.HexColor("#6B7488"))
    pg = cv._pagesize
    cv.drawString(0.8 * inch, 0.45 * inch, "Design Document - Expense Claim Assistant (Phase I)")
    cv.drawRightString(pg[0] - 0.8 * inch, 0.45 * inch, f"Page {doc.page}"); cv.restoreState()

doc = BaseDocTemplate(OUT, pagesize=letter, title="Design Document - Expense Claim Assistant", author="Expense Claim Assistant team")
fp = Frame(0.8 * inch, 0.8 * inch, PW - 1.6 * inch, PH - 1.6 * inch, id="p")
fl = Frame(0.4 * inch, 0.7 * inch, PH - 0.8 * inch, PW - 1.1 * inch, id="l")
doc.addPageTemplates([PageTemplate("portrait", [fp], onPage=footer, pagesize=letter),
                      PageTemplate("landscape", [fl], onPage=footer, pagesize=landscape(letter))])

s = []
s += [Spacer(1, 1.2 * inch), Paragraph("Design Document", T), Paragraph("Expense Claim Assistant", mk("x", "Title", fontSize=16, leading=20, textColor=BRAND, alignment=0)),
      Paragraph("Task-oriented conversational AI | Course S1-26_AIMLCZG521 Conversational AI | Assignment 1, Phase I", SUB),
      Spacer(1, 10), p("<b>Team:</b> Bharat M (2025aa05641, M1 NLU) | Rajeshkumar Pudi (2025aa05763, M2 Policy) | Saravanan Nallamuthu (2025ab05285, M3 Dialogue) | Sweta Gaur (2025aa05644, M4 Integration)"),
      p("<b>Repository tag:</b> assignment-1 &nbsp;&nbsp; <b>Version:</b> 1.0 (Phase I) &nbsp;&nbsp; <b>Date:</b> December 2026"),
      Spacer(1, 14)]
s += tbl([["Section", "Content"],
          ["1", "Purpose, scope and requirements traceability"], ["2", "Architecture overview (component diagram) and turn pipeline"],
          ["3", "Module design and interfaces"], ["4", "Class design (UML class diagram)"], ["5", "Dialogue state and context design"],
          ["6", "Data design"], ["7", "Key algorithms"], ["8", "Error handling and validation"], ["9", "Technology decision table"],
          ["10", "Security, privacy and quality attributes"], ["11", "Design-to-test traceability, limitations and Phase II"]], [0.8, 5.7])
s += [PageBreak()]

# 1
s += [Paragraph("1. Purpose, scope and requirements", H1),
      p("This document describes the design of the Expense Claim Assistant, a conversational application that helps employees file business-expense claims. It guides the user through the missing details, applies a sample expense policy, flags missing documentation, answers policy questions with citations, and files a mock claim. All data is synthetic and no real payments or personal data are involved."),
      Paragraph("1.1 Objectives", H2),
      bl(["O1 intent accuracy at least 90% and O2 slot accuracy at least 90% on the labelled set.", "O3 task completion at least 90% on scripted flows.",
          "O4 all over-limit, missing-receipt and expired claims flagged correctly.", "O5 every policy answer carries a citation.", "O6 at most 6 turns for a standard claim."]),
      Paragraph("1.2 Functional requirements and where they are realised", H2)]
s += tbl([["ID", "Requirement", "Realised by"],
          ["FR1", "Multi-turn slot filling", f"{c('dialogue._apply/_missing/_advance')}, {c('state.ConversationState')}"],
          ["FR2", "Ask for missing fields", f"{c('dialogue._question')} using {c('pending_slot')}"],
          ["FR3", "Apply corrections and re-evaluate", f"change tuples (slot, old, new) in {c('_apply')}; {c('rules.evaluate')}"],
          ["FR4", "Policy Q&amp;A with citation", f"{c('policy_retriever.search')}, {c('dialogue._policy')}"],
          ["FR5", "Flag missing documentation", f"{c('rules.receipt_required')}, status PENDING_DOCS"],
          ["FR6", "Submit and return reference", f"{c('dialogue._submit')}, {c('claims.ClaimService.create')}"],
          ["FR7", "Status lookup", f"{c('dialogue._status')}, {c('claims.ClaimService.get')}"],
          ["FR8", "Validate and handle invalid input", f"{c('dialogue.handle/_apply')}, see section 8"]], [0.5, 2.4, 3.6])

# 2
s += [Paragraph("2. Architecture overview", H1),
      p("The system is a layered, modular monolith: a presentation layer (Vue 3 web UI, command-line client, REST API), an application layer (the dialogue manager and session store), a language-understanding module, a policy-knowledge layer (retriever and rules engine), and a mock back-end (SQLite). Dependencies point downwards, and the dialogue manager is the only component that coordinates the others.")]
s += img("component_diagram.png", 6.9, 3.2, "Figure 1. Component diagram (colour = owning member module).")
s += [Paragraph("2.1 User-to-response pipeline (one turn)", H2)]
s += tbl([["Step", "Processing", "Component"],
          ["1", "Receive message, load session state by id", f"{c('api.chat')} / {c('SessionStore.load')}"],
          ["2", "Input guard: reject messages over 500 characters; empty text becomes the empty intent", c("DialogueManager.handle")],
          ["3", "Preprocess: normalise quotes, collapse whitespace", c("nlu.normalize")],
          ["4", "NLU: intent and entities (date, amount, category, receipt, claim id, yes/no, alcohol), given the slot just asked about", c("nlu.parse")],
          ["5", "Route by intent: cancel, help, status, policy, confirm, deny, claim flow", c("DialogueManager._route")],
          ["6", "Claim flow: validate and write slots, record changes", c("_apply")],
          ["7", "Next action: ask a missing slot, or evaluate and summarise, or submit on confirmation", f"{c('_advance')}, {c('rules.evaluate')}, {c('_submit')}"],
          ["8", "Persist state, log trace, return Reply (text, intent, stage, slots, pending_slot, trace)", f"{c('SessionStore.save')}, {c('Reply')}"]], [0.5, 4.0, 2.0])

# 3
s += [Paragraph("3. Module design and interfaces", H1),
      p("Each module is owned by one team member and has a narrow interface, which keeps the modules independently testable.")]
s += tbl([["Module (owner)", "Responsibility", "Public interface"],
          ["NLU (M1 - Bharat M) nlu.py", "Rule-based intent classification and entity extraction", f"{c('parse(text, today, expecting) -> NLUResult')}"],
          ["Policy retrieval (M2 - Rajeshkumar Pudi) policy_retriever.py", "TF-IDF search over policy sections with citations", f"{c('PolicyRetriever.search(query, category_hint, k)')}"],
          ["Rules engine (M2 - Rajeshkumar Pudi) rules.py", "Deterministic limit, receipt and deadline checks", f"{c('PolicyRules.evaluate(...) -> Evaluation')}; {c('receipt_required')}"],
          ["State (M3 - Saravanan Nallamuthu) state.py", "Dialogue state and JSON persistence per session", f"{c('SessionStore.load/save/delete')}"],
          ["Dialogue manager (M3 - Saravanan Nallamuthu) dialogue.py", "Orchestration, slot filling, corrections, confirmation", f"{c('handle(session_id, message) -> Reply')}"],
          ["Claim service (M4 - Sweta Gaur) claims.py", "Mock back-end (SQLite)", f"{c('create(...) -> dict')}, {c('get(claim_id) -> dict')}"],
          ["Interfaces (M4 - Sweta Gaur) api.py, cli.py, static/", "REST endpoints, terminal client, Vue UI", f"{c('POST /chat')}, {c('POST /reset/{id}')}, {c('GET /health')}"]], [1.8, 2.3, 2.4])

# 4 landscape class diagram
s += [NextPageTemplate("landscape"), PageBreak(), Paragraph("4. Class design", H1)]
s += img("class_diagram.png", 10.1, 6.35, "Figure 2. UML class diagram generated from the source code. Open diagrams/class_diagram.svg for a zoomable version. Diamonds show ownership; dashed arrows show dependencies.")
s += [NextPageTemplate("portrait"), PageBreak()]
s += [p("<b>Reading the diagram.</b> DialogueManager aggregates four collaborators (ClaimService, PolicyRetriever, PolicyRules and SessionStore), which are injected through the factory, so tests can substitute temporary databases and a fixed date. NLU is a module of functions that returns an NLUResult, which owns an Entities record. PolicyRules returns an Evaluation value object, which carries the status and the eligible amount. DialogueManager returns a Reply object to the interface layer.")]

# 5
s += [Paragraph("5. Dialogue state and context design", H1),
      p("Context across turns is carried by the persisted ConversationState (one JSON file per session) and by three mechanisms:"),
      bl([f"<b>Slots:</b> category, amount, date and receipt survive between turns, so a later answer only needs to supply what is missing.",
          f"<b>pending_slot:</b> the slot the bot just asked about. It is passed to the NLU so a bare reply such as \"45\" or \"yes\" is interpreted correctly.",
          f"<b>last_category:</b> topic memory for follow-up policy questions such as \"what is the limit for that?\". A category hint is used only when the user refers back (that, it, this) or is mid-claim, so unrelated questions are not biased."], ordered=True)]
s += tbl([["Field", "Meaning"],
          ["stage", "idle, collecting, confirming or done"], ["slots", "category, amount, date (ISO), receipt (true/false/none)"],
          ["flags", "for example alcohol detected"], ["pending_slot", "slot awaiting an answer, or confirm"],
          ["last_category, last_claim_id", "context for follow-ups and for \"status\" without an id"],
          ["retries, turn, history", "consecutive misunderstood turns (reset offer after 3), turn counter, last 40 messages"]], [2.0, 4.5])
s += img("state_machine.png", 6.9, 2.0, "Figure 3. Dialogue stage state machine.")

# 6
s += [Paragraph("6. Data design", H1),
      Paragraph("6.1 Policy data (data/policy.json)", H2),
      p("Holds the currency, the 30-day claim window, the CAD 25 receipt threshold, five category rules (limit, unit, receipt rule, policy section) and ten policy text sections (ids 1.1 to 3.3), each with keywords used by the retriever.")]
s += tbl([["Category", "Limit (CAD)", "Unit", "Receipt rule", "Section"],
          ["Meals", "50", "per meal", "over CAD 25", "2.1"], ["Ground transport", "100", "per trip", "always", "2.2"],
          ["Lodging", "250", "per night", "always", "2.3"], ["Flights", "800 (pre-approval above)", "per ticket", "always", "2.4"],
          ["Office supplies", "200", "per claim", "always", "2.5"]], [1.6, 1.8, 1.0, 1.3, 0.8])
s += [Paragraph("6.2 Claims database (SQLite table claims)", H2)]
s += tbl([["Column", "Type", "Notes"], ["id", "TEXT, primary key", "CLM-1001 ... (3 seeded, new ids increment)"],
          ["employee, category, expense_date, created", "TEXT", "ISO dates"], ["amount, eligible_amount", "REAL", "CAD"],
          ["receipt", "INTEGER", "0 or 1"], ["status", "TEXT", "Ready for processing, Pending manager approval, On hold - missing receipt, Paid"],
          ["issues, note", "TEXT", "JSON list of issue codes; human-readable next step"]], [2.3, 1.5, 2.7])
s += [Paragraph("6.3 Session data", H2), p("One JSON file per session id in the sessions directory. The id is sanitised to letters, digits, underscore and hyphen, which prevents path traversal. A corrupted file is ignored and a fresh state is started.")]

# 7
s += [Paragraph("7. Key algorithms", H1),
      Paragraph("7.1 Intent classification", H2),
      p("Intents are decided in a fixed priority order: empty, cancel (without claim entities), status (a claim id such as CLM-1002 or status keywords), correction (claim entities plus a marker such as actually, sorry, instead or make it), policy question (weighted policy keywords at least as strong as claim keywords), claim or provide-info (claim keywords or entities), confirm or deny (yes/no forms), greeting, help, and finally out of scope. The slot the bot just asked about lets bare numbers and yes/no answers be read as slot values."),
      Paragraph("7.2 Entity extraction", H2),
      bl(["<b>Dates:</b> ISO, today, yesterday, N days ago, last weekday, D Mon [YYYY], Mon D [YYYY]. Invalid dates such as 31 Feb return an error entity.",
          "<b>Amounts:</b> $ prefix, CAD/dollars suffix, thousands separators, negatives; bare numbers only when a number is expected or a correction marker is present. Date spans, claim ids and durations are blanked before amount extraction.",
          "<b>Category:</b> first keyword match after removing phrases like \"not the taxi\"."]),
      Paragraph("7.3 Policy retrieval", H2),
      p(f"Each section is indexed as title + keywords + text. Term weights are tf x idf with idf = ln((1+n)/(1+df)) + 1, vectors are L2-normalised, and the score is the cosine similarity with the query. A category hint adds 0.30 to matching sections. Results below 0.08 are rejected, and up to two sections within 80% of the top score are returned with their citations."),
      Paragraph("7.4 Rules engine", H2),
      p("A claim gets the highest-priority status among: EXPIRED (older than 30 days, cannot be submitted), NEEDS_APPROVAL (amount above the category limit; eligible amount is capped at the limit; flights above CAD 800 need pre-approval), PENDING_DOCS (receipt required but not provided), and READY. An alcohol mention adds an informational note.")]

# 8
s += [Paragraph("8. Error handling and validation", H1)]
s += tbl([["Situation", "Handling"],
          ["Empty or whitespace message", "Prompt to type a message; no state change"], ["Message over 500 characters", "Rejected with a request to shorten"],
          ["Amount zero or negative", "Error message; slot not set; question repeated"], ["Amount above CAD 10,000", "Rejected as outside processing limit"],
          ["Future date", "Rejected; asks for a valid date"], ["Unreadable or impossible date", "Error showing the text; asks again"],
          ["Date older than 30 days", "Immediate warning; claim cannot be submitted (EXPIRED)"],
          ["Unknown claim id", "Not-found message"], ["Out-of-scope request", "Scope reminder and help hint"],
          ["Repeated misunderstanding", "After 3 misses, offer cancel or help"], ["Corrupted session file", "Fresh state started"],
          ["Server unreachable (UI)", "Error banner in the chat window"]], [2.6, 3.9])

# 9
s += [Paragraph("9. Technology decision table", H1)]
s += tbl([["Decision", "Choice", "Why", "Trade-off / Phase II"],
          ["Intent and entities", "Rule-based, regex", "Deterministic, offline, explainable, easy to test", "Brittle to unseen phrasing; add embedding or LLM fallback"],
          ["Policy Q&amp;A", "Hand-written TF-IDF with citations", "Small corpus; citation is mandatory; no vector DB needed", "No semantic matching; move to RAG over longer policy"],
          ["Compliance decisions", "Deterministic rules engine", "Financial rules must be exact and auditable", "Rules maintained by hand"],
          ["State", "JSON file per session", "Simple and inspectable; survives restarts", "Not concurrency-safe; use Redis or a database"],
          ["Back-end", "SQLite mock service", "Real persistence with zero setup", "Single node"],
          ["Interfaces", "FastAPI, Vue 3 (no build step), CLI", "Callable API plus a demo UI showing live state; Vue bundled locally for offline labs", "No authentication; single user"],
          ["Responses", "Templates", "Predictable, no hallucination", "Less fluent; guarded LLM paraphrase in Phase II"]], [1.2, 1.5, 2.1, 1.7])

# 10
s += [Paragraph("10. Security, privacy and quality attributes", H1),
      bl(["<b>Data:</b> synthetic only; no credentials or personal data in the repository; configuration through environment variables with an example file.",
          "<b>Input safety:</b> length limit, strict parsing, sanitised session ids, parameterised SQL.",
          "<b>Reproducibility:</b> the date can be pinned (EXPENSE_TODAY); tests use temporary databases and sessions; no random or model components.",
          "<b>Testability:</b> dependency injection through the factory; 28 automated tests.",
          "<b>Observability:</b> one structured trace log line per turn (session, intent, entities).",
          "<b>Performance:</b> in-memory retrieval over ten sections and rule evaluation; no model inference. Latency is to be measured over repeated calls in the report."])]

# 11
s += [Paragraph("11. Traceability, limitations and Phase II", H1),
      Paragraph("11.1 Design-to-test traceability", H2)]
s += tbl([["Design element", "Verified by"],
          ["Slot filling, context, missing info (FR1, FR2)", "test_uc1, test_uc2, test_state_persists_across_manager_instances"],
          ["Corrections (FR3)", "test_uc3, test_uc3b"], ["Policy Q&amp;A and follow-ups (FR4)", "test_uc4, test_uc6"],
          ["Documentation and approval flags (FR5)", "test_uc2, test_uc5, test_alcohol_flagged"], ["Status lookup (FR7)", "test_uc7"],
          ["Validation and error handling (FR8)", "test_edge_cases.py (8 parametrised inputs, expired claim, over-long, retries, cancel, path traversal)"],
          ["API and UI delivery", "test_api.py"], ["NLU parsing", "test_nlu.py and scripts/evaluate.py"]], [3.0, 3.5])
s += [Paragraph("11.2 Known limitations", H2),
      bl(["Rule-based NLU fails on phrasing it was not written for; the evaluation set was written by the team, so reported accuracy is optimistic.",
          "One currency, one expense per claim, one user; no receipt upload or OCR.", "JSON session store is not safe for concurrent writers.", "Responses are templated rather than generated."]),
      Paragraph("11.3 Phase II extension", H2),
      bl(["Embedding or LLM fallback for intent and entities, with guarded response paraphrasing.", "Retrieval-augmented generation over a longer policy document.",
          "Multi-item claims, receipt upload and OCR, approver workflow with tool calling.", "Security testing (prompt injection, red teaming) and AgentOps logging and dashboards."])]

doc.build(s)
print("built")
