#!/usr/bin/env bash
# Linux lab setup + verification script. Usage:  bash setup_and_run.sh [--chat]
# Prints hostname/date/versions first so the terminal screenshot is valid evidence.
set -e
cd "$(dirname "$0")"
echo "=== ENVIRONMENT EVIDENCE ==="
echo "Host: $(hostname) | User: $(whoami) | Date: $(date)"
PY=$(command -v python3 || command -v python)
$PY --version

echo "=== 1. Creating virtual environment ==="
$PY -m venv .venv
source .venv/bin/activate
pip install --upgrade pip -q
echo "=== 2. Installing dependencies ==="
pip install -r requirements.txt -q
pip freeze | grep -iE "fastapi|uvicorn|pytest|pydantic|httpx"
[ -f .env ] || cp .env.example .env

echo "=== 3. Running tests ==="
python -m pytest -v
echo "=== 4. Generating transcripts (docs/transcripts.md) ==="
python -m scripts.run_transcripts
echo "=== 5. Evaluation metrics (docs/metrics.json) ==="
python -m scripts.evaluate
echo "=== 6. Claims DB check ==="
python -c "import sqlite3,os;print(sqlite3.connect('claims.db').execute('select id,category,amount,status from claims').fetchall() if os.path.exists('claims.db') else 'claims.db is created on first CLI/API run')"

echo "=== DONE. Next: 'source .venv/bin/activate' then:"
echo "  python -m app.cli --verbose                 (terminal chat)"
echo "  uvicorn app.api:app --host 0.0.0.0 --port 8000   (API docs at /docs)"
[ "$1" = "--chat" ] && python -m app.cli --verbose
