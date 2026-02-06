@echo off
REM Batch script to start the frontend development server

echo Starting the Todo Frontend...
cd /d "%~dp0\..\frontend"

REM Check if node_modules exists, if not install dependencies
if not exist node_modules (
    echo Installing frontend dependencies...
    npm install
)

REM Start the frontend development server
npm run dev