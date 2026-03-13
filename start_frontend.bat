@echo off
title ELS Frontend Server
cd /d "%~dp0"
cd frontend
echo Starting ELS Frontend Server...
echo Frontend will run in this window
echo.
npm run dev
pause
