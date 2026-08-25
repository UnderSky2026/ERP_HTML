Write-Host "====================================="
Write-Host " ERP_HTML VENV SETUP"
Write-Host "====================================="

Set-Location $PSScriptRoot

Write-Host ""
Write-Host "[1] Leave venv if active"

if ($env:VIRTUAL_ENV) {
    Remove-Item Env:VIRTUAL_ENV -ErrorAction SilentlyContinue
    Write-Host "[INFO] venv exited"
}
else {
    Write-Host "[INFO] no active venv"
}

Write-Host ""
Write-Host "[2] Remove old .venv"

if (Test-Path ".venv") {
    Remove-Item ".venv" -Recurse -Force
    Write-Host "[INFO] old .venv removed"
}
else {
    Write-Host "[INFO] no old .venv"
}

Write-Host ""
Write-Host "[3] Create venv"

python -m venv .venv --without-pip

Write-Host ""
Write-Host "[4] Install pip"

.\.venv\Scripts\python.exe -m ensurepip --upgrade

Write-Host ""
Write-Host "[5] Check pip"

.\.venv\Scripts\python.exe -m pip --version

Write-Host ""
Write-Host "[6] Install Flask"

.\.venv\Scripts\python.exe -m pip install flask

Write-Host ""
Write-Host "[7] Check Flask"

.\.venv\Scripts\python.exe -c "import flask; print(flask.__version__)"

Write-Host ""
Write-Host "====================================="
Write-Host " SETUP COMPLETE"
Write-Host "====================================="