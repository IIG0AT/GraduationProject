$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BackendRoot = Join-Path $ProjectRoot "backend"

Set-Location $BackendRoot

python -m pip install -r requirements.txt

$env:MEDICAL_AI_RECORD_STORE_BACKEND = if ($env:MEDICAL_AI_RECORD_STORE_BACKEND) {
    $env:MEDICAL_AI_RECORD_STORE_BACKEND
} else {
    "json"
}

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

