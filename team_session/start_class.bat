@echo off
REM Starts the class server on this Windows laptop. Double-click it, or run it from this folder.
REM First time only, it makes a Python environment and installs what requirements.txt lists.
cd /d "%~dp0"
if not exist .venv (
  echo Setting up for the first time. This takes a minute...
  py -3 -m venv .venv || python -m venv .venv
  call .venv\Scripts\activate.bat
  python -m pip install -r requirements.txt
) else (
  call .venv\Scripts\activate.bat
)
if not exist .env echo No .env file yet, so the rule-based stand-in Mediator will run. See CLASS_DAY_WINDOWS.md, step 3.
echo.
echo Your laptop's address for students (look for "IPv4 Address" under Wi-Fi):
ipconfig | findstr /i "IPv4"
echo.
echo Students open  http://THAT-ADDRESS:8000/        Admin page  http://localhost:8000/admin
echo Keep this window open for the whole session. Press Ctrl+C here to stop.
echo.
uvicorn server.app:app --host 0.0.0.0 --port 8000
pause
