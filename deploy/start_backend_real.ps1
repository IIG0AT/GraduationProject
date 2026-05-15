$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$BackendRoot = Join-Path $ProjectRoot "backend"
$ModelRequirements = Join-Path $ProjectRoot "model\requirements.txt"
$DefaultWeights = Join-Path $ProjectRoot "model\weights\resnet18_chest_xray.pth"

Set-Location $BackendRoot

python -m pip install -r requirements.txt
python -m pip install -r $ModelRequirements

$env:MEDICAL_AI_RECORD_STORE_BACKEND = if ($env:MEDICAL_AI_RECORD_STORE_BACKEND) {
    $env:MEDICAL_AI_RECORD_STORE_BACKEND
} else {
    "json"
}

$env:MEDICAL_AI_AI_MODE = "real"
$env:MEDICAL_AI_MODEL_WEIGHTS_PATH = if ($env:MEDICAL_AI_MODEL_WEIGHTS_PATH) {
    $env:MEDICAL_AI_MODEL_WEIGHTS_PATH
} else {
    $DefaultWeights
}

if (-not (Test-Path -LiteralPath $env:MEDICAL_AI_MODEL_WEIGHTS_PATH)) {
    Write-Host "未找到 ResNet18 权重文件：" -ForegroundColor Yellow
    Write-Host $env:MEDICAL_AI_MODEL_WEIGHTS_PATH -ForegroundColor Yellow
    Write-Host "请先训练模型，或使用 start_backend.ps1 启动模拟演示模式。" -ForegroundColor Yellow
}

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
