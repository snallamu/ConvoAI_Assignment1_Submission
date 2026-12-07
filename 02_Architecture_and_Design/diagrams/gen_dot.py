"""Generates the UML class diagram, component diagram and dialogue state machine as .dot sources (render with graphviz)."""
from html import escape

COL = {"M1": "#E3F2FD", "M2": "#E8F5E9", "M3": "#FFF3E0", "M4": "#F3E5F5"}

def cls(name, attrs, methods, owner, stereo=None):
    a = "".join(f'<TR><TD ALIGN="LEFT">{escape(x)}</TD></TR>' for x in attrs) or '<TR><TD> </TD></TR>'
    m = "".join(f'<TR><TD ALIGN="LEFT">{escape(x)}</TD></TR>' for x in methods) or '<TR><TD> </TD></TR>'
    st = f'<TR><TD><I>&lt;&lt;{stereo}&gt;&gt;</I></TD></TR>' if stereo else ""
    return (f'{name} [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" BGCOLOR="{COL[owner]}">'
            f'{st}<TR><TD><B>{escape(name)}</B></TD></TR><HR/>{a}<HR/>{m}</TABLE>>];')

lines = ['digraph G { rankdir=TB; nodesep=0.35; ranksep=0.7; splines=true; node [shape=plain, fontname="Helvetica", fontsize=10]; edge [fontname="Helvetica", fontsize=9];',
 'labelloc=t; label=<<B>Figure: UML class diagram - Expense Claim Assistant (Phase I)</B><BR/>colour = owning member module (M1 blue, M2 green, M3 orange, M4 purple)>;']
lines += [
 cls("ApiApp", ["app: FastAPI", "dm: DialogueManager"], ["health()", "chat(body: ChatIn)", "reset(session_id)", "root()"], "M4", "module api.py"),
 cls("Factory", [], ["build_manager(session_dir, db_path, today): DialogueManager"], "M4", "module factory.py"),
 cls("DialogueManager", ["claims: ClaimService", "retriever: PolicyRetriever", "store: SessionStore", "rules: PolicyRules", "employee: str", "today: date"],
     ["handle(session_id, message): Reply", "reset(session_id)", "_route(st, nlu): str", "_apply(st, nlu): (changes, errors)", "_missing(st): slot", "_advance(st): str", "_summary(st): str", "_submit(st): str", "_policy(st, nlu): str", "_status(st, claim_id): str"], "M3"),
 cls("Reply", ["text: str", "intent: str", "stage: str", "slots: dict", "pending_slot: str", "trace: dict"], ["to_dict(): dict"], "M3"),
 cls("ConversationState", ["session_id: str", "stage: idle|collecting|confirming|done", "slots: {category, amount, date, receipt}", "flags: dict", "pending_slot: str", "last_category: str", "last_claim_id: str", "retries: int", "turn: int", "history: list"],
     ["reset_claim()", "to_dict(): dict"], "M3"),
 cls("SessionStore", ["dir: Path"], ["load(sid): ConversationState", "save(state)", "delete(sid)"], "M3"),
 cls("NLU", [], ["parse(text, today, expecting): NLUResult", "normalize(text)", "extract_date(text, today)", "extract_amount(text, allow_bare)", "extract_category(text)", "extract_receipt(text)", "yes_no(text)"], "M1", "module nlu.py"),
 cls("NLUResult", ["intent: str", "entities: Entities", "text: str", "scores: dict"], [], "M1"),
 cls("Entities", ["category: str", "amount: float", "date: date", "date_error: str", "receipt: bool", "claim_id: str", "yes_no: str", "alcohol: bool"], ["any_claim_entity(): bool"], "M1"),
 cls("PolicyRetriever", ["sections: list", "threshold: float", "idf: dict", "vecs: list"], ["search(query, category_hint, k): [(section, score)]", "_vec(tokens): dict"], "M2"),
 cls("PolicyRules", ["currency: str", "window: int", "threshold: float", "categories: dict"], ["label(cat): str", "receipt_required(cat, amount): bool", "evaluate(cat, amount, date, receipt, today, alcohol)"], "M2"),
 cls("Evaluation", ["status: READY|NEEDS_APPROVAL|PENDING_DOCS|EXPIRED", "eligible_amount: float", "issues: list"], ["submittable: bool", "status_text: str"], "M2"),
 cls("ClaimService", ["db: sqlite3.Connection"], ["create(employee, category, amount, expense_date, receipt, ...): dict", "get(claim_id): dict", "_next_id(): str"], "M4"),
]
E = [
 'ApiApp -> DialogueManager [arrowhead=vee, label="uses"];',
 'Factory -> DialogueManager [arrowhead=vee, style=dashed, label="creates"];',
 'DialogueManager -> ClaimService [arrowtail=odiamond, dir=back, label="1"];',
 'DialogueManager -> PolicyRetriever [arrowtail=odiamond, dir=back, label="1"];',
 'DialogueManager -> PolicyRules [arrowtail=odiamond, dir=back, label="1"];',
 'DialogueManager -> SessionStore [arrowtail=odiamond, dir=back, label="1"];',
 'DialogueManager -> NLU [arrowhead=vee, style=dashed, label="calls parse()"];',
 'DialogueManager -> Reply [arrowhead=vee, style=dashed, label="returns"];',
 'SessionStore -> ConversationState [arrowhead=vee, style=dashed, label="loads / saves"];',
 'NLU -> NLUResult [arrowhead=vee, style=dashed, label="returns"];',
 'NLUResult -> Entities [arrowtail=diamond, dir=back, label="1"];',
 'PolicyRules -> Evaluation [arrowhead=vee, style=dashed, label="returns"];',
]
open("class_diagram.dot", "w").write("\n".join(lines + E + ["}"]))

comp = '''digraph C { rankdir=LR; nodesep=0.4; ranksep=0.7; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=10]; edge [fontname="Helvetica", fontsize=9];
labelloc=t; label=<<B>Figure: Component diagram</B>>;
User [shape=ellipse, fillcolor="#FFFFFF"];
subgraph cluster_ui { label="Presentation (M4)"; style=dashed; UI [label="Vue 3 chat UI\\nstatic/app.js", fillcolor="#F3E5F5"]; CLI [label="CLI\\ncli.py", fillcolor="#F3E5F5"]; API [label="FastAPI\\napi.py  POST /chat", fillcolor="#F3E5F5"]; }
subgraph cluster_core { label="Application logic (M3)"; style=dashed; DM [label="Dialogue Manager\\ndialogue.py", fillcolor="#FFF3E0"]; ST [label="Session store (JSON)\\nstate.py", shape=cylinder, fillcolor="#FFF3E0"]; }
subgraph cluster_nlu { label="Understanding (M1)"; style=dashed; NLU [label="NLU\\nnlu.py", fillcolor="#E3F2FD"]; }
subgraph cluster_know { label="Policy knowledge (M2)"; style=dashed; RET [label="TF-IDF retriever\\npolicy_retriever.py", fillcolor="#E8F5E9"]; RUL [label="Rules engine\\nrules.py", fillcolor="#E8F5E9"]; POL [label="policy.json", shape=cylinder, fillcolor="#E8F5E9"]; }
subgraph cluster_back { label="Back-end (M4)"; style=dashed; CS [label="Claim service\\nclaims.py", fillcolor="#F3E5F5"]; DB [label="SQLite claims.db", shape=cylinder, fillcolor="#F3E5F5"]; }
User -> UI; User -> CLI; UI -> API [label="HTTP JSON"]; CLI -> DM; API -> DM;
DM -> NLU [label="parse()"]; NLU -> DM [label="intent + entities", style=dashed];
DM -> ST [dir=both, label="load/save"]; DM -> RET [label="search()"]; DM -> RUL [label="evaluate()"];
RET -> POL; RUL -> POL; DM -> CS [label="create/get"]; CS -> DB;
}'''
open("component_diagram.dot", "w").write(comp)

state = '''digraph S { rankdir=LR; node [shape=ellipse, style=filled, fillcolor="#FFF3E0", fontname="Helvetica", fontsize=10]; edge [fontname="Helvetica", fontsize=9];
labelloc=t; label=<<B>Figure: Dialogue stage state machine (ConversationState.stage)</B>>;
start [shape=point]; idle; collecting; confirming; done;
start -> idle;
idle -> collecting [label="claim intent / entities"];
collecting -> collecting [label="slot filled, still missing a slot\\n(ask next question)"];
collecting -> confirming [label="all required slots filled\\n(show summary)"];
confirming -> confirming [label="correction\\n(update slot, re-evaluate)"];
confirming -> collecting [label="'no' (change something)"];
confirming -> done [label="'yes' and not EXPIRED\\n(create claim CLM-n)"];
done -> collecting [label="new claim request"];
collecting -> idle [label="cancel"]; confirming -> idle [label="cancel"];
idle -> idle [label="policy / status / help\\n(no state change)"];
}'''
open("state_machine.dot", "w").write(state)
