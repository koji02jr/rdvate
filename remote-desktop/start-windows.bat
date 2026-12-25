@echo off
cd /d "%~dp0"
if not exist .venv (
  echo First run: setting things up...
  py -3 -m venv .venv || python -m venv .venv
  .venv\Scripts\python -m pip install --upgrade pip >nul
  .venv\Scripts\python -m pip install -r requirements.txt
)
.venv\Scripts\python server.py %*
pause
