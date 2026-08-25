Set-Location $PSScriptRoot
Write-Host "ERP START"
Write-Host "CWD = $PWD"
.\.venv\Scripts\python.exe web\run_server.py
