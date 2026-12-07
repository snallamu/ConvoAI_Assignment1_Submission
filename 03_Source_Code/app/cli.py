"""MODULE 4c - Command-line chat interface.   Run:  python -m app.cli [--session demo]"""
import argparse
import logging

from .factory import build_manager


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="cli-demo")
    ap.add_argument("--verbose", action="store_true", help="print NLU trace for each turn")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO if a.verbose else logging.WARNING, format="[trace] %(message)s")
    dm = build_manager()
    print("Expense Claim Assistant (type 'quit' to exit, 'help' for options)")
    while True:
        try:
            msg = input("you> ")
        except (EOFError, KeyboardInterrupt):
            break
        if msg.strip().lower() in {"quit", "exit"}:
            break
        print("bot>", dm.handle(a.session, msg).text, "\n")


if __name__ == "__main__":
    main()
