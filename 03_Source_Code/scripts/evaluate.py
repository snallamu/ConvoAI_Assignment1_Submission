"""Offline evaluation of NLU (MODULE 1) + end-to-end task completion.
Run:  python -m scripts.evaluate     -> prints metrics and writes docs/metrics.json"""
import datetime as dt
import json
import tempfile
from collections import Counter
from pathlib import Path

from app.config import DATA_DIR
from app.factory import build_manager
from app.nlu import parse

T = dt.date(2026, 12, 4)


def main():
    data = json.loads((DATA_DIR / "eval_set.json").read_text())
    # --- intent accuracy + per-intent errors
    ok, errs = 0, []
    for text, gold in data["intents"]:
        pred = parse(text, T).intent
        ok += pred == gold
        if pred != gold:
            errs.append((text, gold, pred))
    # --- slot accuracy (exact match per slot)
    hit = tot = 0
    for text, gold in data["slots"]:
        e = parse(text, T).entities
        got = {"category": e.category, "amount": e.amount, "date": e.date.isoformat() if e.date else None}
        for k, v in gold.items():
            tot += 1; hit += got[k] == v
    # --- end-to-end: task completion rate and turns-to-completion on scripted dialogues
    flows = [["I spent $42 on lunch yesterday", "yes", "yes"],
             ["claim a taxi", "$35", "2026-12-01", "yes", "yes"],
             ["dinner $58 on 2026-12-02 with receipt", "actually 45", "yes"],
             ["flight $950 on 2026-11-20 I have the receipt", "yes"],
             ["hotel $200 yesterday with receipt", "yes"]]
    done, turns = 0, []
    for f in flows:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            dm = build_manager(Path(d) / "s", Path(d) / "c.db", T)
            for i, m in enumerate(f, 1):
                r = dm.handle("e", m)
            if r.stage == "done":
                done += 1; turns.append(len(f))
    m = {"intent_accuracy": round(ok / len(data["intents"]), 3), "n_intent": len(data["intents"]),
         "slot_accuracy": round(hit / tot, 3), "n_slot": tot,
         "task_completion_rate": round(done / len(flows), 3),
         "avg_turns_to_completion": round(sum(turns) / max(1, len(turns)), 2)}
    print(json.dumps(m, indent=2)); print("Intent errors:", errs)
    Path("docs/metrics.json").write_text(json.dumps({**m, "intent_errors": errs}, indent=2))


if __name__ == "__main__":
    main()
