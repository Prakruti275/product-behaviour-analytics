@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\streamlit.exe" (
    echo Install requirements first using the README.
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m streamlit run app/dashboard.py
if errorlevel 1 pause
