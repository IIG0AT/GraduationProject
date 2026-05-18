@echo off
setlocal
cd /d "%~dp0"

echo Starting Medical Image AI Assistant - real model mode...
echo Backend and frontend windows will open automatically.
echo.
powershell -NoExit -ExecutionPolicy Bypass -File "%~dp0start_all_real.ps1"
