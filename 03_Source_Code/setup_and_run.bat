@echo off
REM Windows equivalent of setup_and_run.sh
cd /d "%~dp0"
echo === ENVIRONMENT EVIDENCE === & hostname & date /t & time /t & python --version
python -m venv .venv
call .venv\Scripts\activate.bat
pip install --upgrade pip -q
pip install -r requirements.txt -q
if not exist .env copy .env.example .env
python -m pytest -v
python -m scripts.run_transcripts
python -m scripts.evaluate
echo === DONE. Run: python -m app.cli --verbose
