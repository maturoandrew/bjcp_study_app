@echo off
echo Starting BJCP Study App...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from https://python.org
    pause
    exit /b 1
)

REM Check if styles.json exists
if not exist "styles.json" (
    echo Error: styles.json not found
    echo Please ensure styles.json is in the same directory as this batch file
    pause
    exit /b 1
)

REM Run the launcher script
echo Running launcher script...
python run_app.py

REM Pause to see any error messages
pause 