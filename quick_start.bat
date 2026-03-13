@echo off
title ELS Quick Start
echo ===========================================
echo   Event Logistics Swarm - Quick Start
echo ===========================================
echo.

:: Check and stop existing processes
echo Checking ports...
for /f "tokens=1,2" %%a in ('netstat -ano ^| findstr :3000') do (
    echo Port 3000 in use by PID %%b, stopping...
    taskkill /PID %%b /F 2>nul
)

for /f "tokens=1,2" %%a in ('netstat -ano ^| findstr :8000') do (
    echo Port 8000 in use by PID %%b, stopping...
    taskkill /PID %%b /F 2>nul
)

echo Starting clean servers...

:: Start Backend
echo.
echo Starting Backend (Port 8000)...
cd /d "%~dp0"
cd backend
start "ELS Backend" cmd /k "title ELS Backend && venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload"

:: Wait for backend
timeout /t 3 /nobreak > nul

:: Start Frontend  
echo.
echo Starting Frontend (Port 3000)...
cd ..\frontend
start "ELS Frontend" cmd /k "title ELS Frontend && npm run dev"

:: Create logs directory
cd ..
if not exist logs mkdir logs

:: Write startup logs
echo [%date% %time%] ELS Servers Started > logs\startup.log
echo Backend: http://127.0.0.1:8000 >> logs\startup.log
echo Frontend: http://localhost:3000 >> logs\startup.log
echo API Docs: http://127.0.0.1:8000/docs >> logs\startup.log

:: Final status
echo.
echo ===========================================
echo   ELS Servers Started Successfully!
echo ===========================================
echo.
echo Frontend: http://localhost:3000
echo Backend:  http://127.0.0.1:8000
echo API Docs:  http://127.0.0.1:8000/docs
echo Logs:     ./logs/
echo.
echo Close server windows to stop.
echo.
pause
