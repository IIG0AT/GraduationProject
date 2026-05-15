$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$SchemaPath = Join-Path $ProjectRoot "database\schema.sql"
$SeedPath = Join-Path $ProjectRoot "database\seed.sql"

$mysql = Get-Command mysql -ErrorAction SilentlyContinue
if (-not $mysql) {
    Write-Host "mysql command was not found. Please install MySQL and add mysql to PATH first."
    exit 1
}

$RootUser = Read-Host "Enter MySQL admin username, usually root"
$RootPassword = Read-Host "Enter MySQL admin password" -AsSecureString
$Bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($RootPassword)
$PlainPassword = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($Bstr)

try {
    mysql -u $RootUser "-p$PlainPassword" -e "CREATE USER IF NOT EXISTS 'medical_ai'@'localhost' IDENTIFIED BY 'medical_ai_password';"
    Get-Content -LiteralPath $SchemaPath -Raw -Encoding UTF8 | mysql -u $RootUser "-p$PlainPassword"
    mysql -u $RootUser "-p$PlainPassword" -e "GRANT ALL PRIVILEGES ON medical_image_ai.* TO 'medical_ai'@'localhost'; FLUSH PRIVILEGES;"
    Get-Content -LiteralPath $SeedPath -Raw -Encoding UTF8 | mysql -u $RootUser "-p$PlainPassword"
    Write-Host "MySQL initialization finished."
    Write-Host "Before starting backend, you can set:"
    Write-Host '$env:MEDICAL_AI_RECORD_STORE_BACKEND = "mysql"'
    Write-Host '$env:MEDICAL_AI_DATABASE_URL = "mysql+pymysql://medical_ai:medical_ai_password@127.0.0.1:3306/medical_image_ai?charset=utf8mb4"'
}
finally {
    if ($Bstr -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($Bstr)
    }
}
