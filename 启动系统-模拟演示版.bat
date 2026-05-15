@echo off
setlocal
cd /d "%~dp0"

echo Starting Medical Image AI Assistant - mock demo mode...
echo.
powershell -NoExit -ExecutionPolicy Bypass -File "%~dp0deploy\start_all.ps1"

