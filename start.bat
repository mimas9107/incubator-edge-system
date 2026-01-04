@echo off
echo =========================================
echo Incubator Edge System - Quick Start
echo =========================================
echo.

REM Check if venv exists
if not exist "venv" (
    echo Warning: Virtual environment not found, creating...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
    echo Dependencies installed
) else (
    call venv\Scripts\activate.bat
    echo Using existing virtual environment
)

echo.
echo Please select startup mode:
echo 1. Start Central Server (Monitoring Center)
echo 2. Start Edge Node
echo 3. Start Both (Development Mode)
echo.
set /p choice="Enter option [1-3]: "

if "%choice%"=="1" (
    echo.
    echo Starting Central Server...
    echo Dashboard: http://localhost:5000
    python central\central_server.py
) else if "%choice%"=="2" (
    echo.
    echo Starting Edge Node...
    python node\host_runtime.py
) else if "%choice%"=="3" (
    echo.
    echo Starting both Central Server and Edge Node...
    echo Dashboard: http://localhost:5000
    echo.
    
    start "Central Server" python central\central_server.py
    timeout /t 3 /nobreak
    python node\host_runtime.py
) else (
    echo Invalid option
    pause
    exit /b 1
)

pause
