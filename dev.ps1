Write-Host "====================================="
Write-Host " ERP_HTML DEV START"
Write-Host "====================================="

Set-Location $PSScriptRoot

Write-Host ""
Write-Host "[1] Activate venv"

& ".\.venv\Scripts\Activate.ps1"

Write-Host ""
Write-Host "[2] Start ERP server"

python web\run_server.py