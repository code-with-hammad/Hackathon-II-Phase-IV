@echo off
REM Script to ensure backend is running before starting frontend

echo Checking if backend is running...

REM Test if backend is accessible
node test_backend_connection.js

REM Check the result and start backend if needed
echo.
echo Starting backend server in background...
start /min cmd /c "cd /d "%~dp0\backend" && python server.py"

REM Wait for backend to start
echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

REM Start frontend
echo Starting frontend...
cd /d "%~dp0\frontend" && npm run dev