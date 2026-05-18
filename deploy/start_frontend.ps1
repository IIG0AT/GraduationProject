$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$FrontendRoot = Join-Path $ProjectRoot "frontend"

Set-Location $FrontendRoot

if (-not (Test-Path -LiteralPath (Join-Path $FrontendRoot "node_modules"))) {
    npm install
}

npm run dev -- --strictPort
