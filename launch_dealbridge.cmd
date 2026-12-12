@echo off
setlocal
set DEBUG=true
cd /d "%~dp0"
start "DealBridge AI" /b ".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
timeout /t 6 /nobreak >nul
start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" http://127.0.0.1:8000/
del "%~f0"
