@echo off
echo ==================================
echo Classroom Diarizer Backend Setup
echo ==================================

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
echo WARNING: This may take 10-15 minutes on first run...
pip install -r requirements.txt

REM Create .env if it doesn't exist
if not exist ".env" (
    echo Creating .env from .env.example...
    copy .env.example .env
)

echo.
echo Setup complete!
echo.
echo To start the backend:
echo   venv\Scripts\activate
echo   python main.py
echo.
pause
