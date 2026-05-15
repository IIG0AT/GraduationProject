$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BackendRoot = Join-Path $ProjectRoot "backend"

Set-Location $BackendRoot

python -m pip install -r requirements.txt

$env:MEDICAL_AI_RECORD_STORE_BACKEND = "mysql"
$env:MEDICAL_AI_DATABASE_URL = if ($env:MEDICAL_AI_DATABASE_URL) {
    $env:MEDICAL_AI_DATABASE_URL
} else {
    "mysql+pymysql://medical_ai:medical_ai_password@127.0.0.1:3306/medical_image_ai?charset=utf8mb4"
}

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

