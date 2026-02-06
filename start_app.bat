@echo off
REM Batch script to start both frontend and backend servers

echo Starting the Todo App (Full Stack)...

REM Start backend in a new window
start cmd /k "cd /d \"%~dp0\backend\" && echo Starting Backend Server... && python server.py"

REM Wait a moment for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend in a new window
start cmd /k "cd /d \"%~dp0\frontend\" && echo Starting Frontend Server... && npm run dev"

echo Both servers started successfully!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
pause