@echo off
title ELS Backend Server
cd /d "%~dp0"
cd backend
echo Starting ELS Backend Server...
echo Backend will run in this window
echo.
venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
pause
