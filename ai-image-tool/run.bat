@echo off
SETLOCAL EnableDelayedExpansion

title AI Image Studio — CPU Launcher
echo =======================================================
echo          AI IMAGE STUDIO — CPU-FIRST LAUNCHER
echo =======================================================
echo.

cd /d "%~dp0"

:: Check if Python is installed
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python 3 is not found in system PATH.
    echo Please install Python 3.10+ and add it to your PATH.
    pause
    exit /b 1
)

:: Create Virtual Environment if missing
if not exist ".venv" (
    echo [INFO] Creating Python virtual environment (.venv)...
    python -m venv .venv
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

:: Activate Virtual Environment
echo [INFO] Activating virtual environment...
call .venv\Scripts\activate.bat

:: Install / Update Dependencies
echo [INFO] Checking and installing dependencies...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Dependency installation failed. Check your internet connection.
    pause
    exit /b 1
)

:: Launch browser in background after 3 seconds
start "" powershell -Command "Start-Sleep -s 3; Start-Process 'http://localhost:8000'"

:: Start FastAPI Server
echo.
echo =======================================================
echo [SUCCESS] Server starting at http://localhost:8000
echo First launch will download open-source model (~1.2 GB).
echo Press Ctrl+C in this window to stop the application.
echo =======================================================
echo.

python -m uvicorn app:app --host 0.0.0.0 --port 8000

pause
