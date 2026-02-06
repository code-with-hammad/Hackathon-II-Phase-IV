@echo off
REM Batch script to start the backend server

echo Starting the Todo Backend API...
cd /d "%~dp0\..\backend"

REM Check if virtual environment exists
if exist venv (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Warning: Virtual environment not found. Make sure you have installed dependencies.
)

REM Install dependencies if requirements.txt exists
if exist requirements.txt (
    pip install -r requirements.txt
)

REM Start the server
python server.py