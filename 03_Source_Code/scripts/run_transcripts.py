"""Generates docs/transcripts.md - the conversation transcripts required for the report (D3).
Run:  python -m scripts.run_transcripts          (date pinned to 2026-12-04 for reproducibility)"""
import datetime as dt
import tempfile
from pathlib import Path

from app.factory import build_manager

TODAY = dt.date(2026, 12, 4)
SCENARIOS = {
    "UC1 - Complete claim with context carried across turns": [
        "I spent $42 on lunch yesterday", "yes", "yes"],
    "UC2 - Missing information is requested slot by slot": [
        "I want to claim a taxi", "$35", "2026-12-01", "no receipt", "yes"],
    "UC3 - User correction recalculates the policy result": [
        "I had dinner for $58 on 2026-12-02 and I have the receipt", "actually it was 45", "yes"],
    "UC4 - Policy question with citation and context follow-up": [
        "What is the hotel limit?", "and do I need a receipt for that?", "How long until I get paid?"],
    "UC5 - Over-limit flight routed for approval (one-shot extraction)": [
        "I bought a flight for $950 on 2026-11-20, I have the receipt", "yes"],
    "UC6 - Policy question in the middle of a claim, then resume": [
        "claim a taxi ride", "what's the limit for that?", "$80", "yesterday", "yes I have it", "yes", "yes", "status of CLM-1004"],
    "UC7 - Claim status lookup": ["status of CLM-1002", "where is CLM-1003"],
}
for i, m in enumerate(["-20 for lunch", "$0 lunch", "I spent $50 on lunch on 2027-01-10", "lunch $30 on 2026-09-01",
                       "$1,000,000 taxi", "status of CLM-9999", "tell me a joke", "   ", "my claim for 31 feb 2026 $20 lunch"], 1):
    SCENARIOS[f"NEG{i} - Edge/invalid input"] = [m]
SCENARIOS["NEG10 - Unrecognised replies while a slot is pending, then cancel"] = [
    "I want to claim a taxi", "blah", "what??", "asdf", "cancel"]


def main():
    out = ["# Conversation transcripts (auto-generated)\n", f"Pinned date: {TODAY}\n"]
    for title, msgs in SCENARIOS.items():
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            dm = build_manager(Path(d) / "s", Path(d) / "c.db", TODAY)
            out.append(f"\n## {title}\n```")
            for m in msgs:
                r = dm.handle("t", m)
                out.append(f"USER: {m!r}\nBOT [{r.intent}/{r.stage}]: {r.text}\n")
            out.append("```")
    Path("docs/transcripts.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
