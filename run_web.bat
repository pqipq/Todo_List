@echo off
cd /d "%~dp0"

echo ===============================
echo TODO List Web Server Starting...
echo ===============================

call ..\.venv\Scripts\activate.bat

python -m pip show flask >nul 2>&1
if errorlevel 1 (
    echo Flask가 설치되어 있지 않아 설치합니다...
    python -m pip install flask
)

start http://127.0.0.1:5000

python app.py

pause