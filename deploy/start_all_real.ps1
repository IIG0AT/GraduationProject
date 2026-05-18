$ErrorActionPreference = "Stop"

$BackendScript = Join-Path $PSScriptRoot "start_backend_real.ps1"
$FrontendScript = Join-Path $PSScriptRoot "start_frontend.ps1"

Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$BackendScript`"" -WindowStyle Normal
Start-Sleep -Seconds 3
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$FrontendScript`"" -WindowStyle Normal

Write-Host "Real model demo is starting..." -ForegroundColor Green
Write-Host "Frontend: http://127.0.0.1:5173" -ForegroundColor Cyan
Write-Host "Backend API: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
Start-Sleep -Seconds 2
Start-Process "http://127.0.0.1:5173"
