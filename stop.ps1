Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$PORT = 5000
if ($env:ERP_PORT) { $PORT = [int]$env:ERP_PORT }

Write-Host "Stopping server on port $PORT ..."

$lines = netstat -ano | Select-String ":$PORT\s+.*LISTENING"
if (!$lines) {
  Write-Host "No LISTENING process found on port $PORT"
  exit 0
}

# 1行目からPIDを抜く
$parts = ($lines[0].ToString() -split "\s+")
$pid = $parts[-1]

Write-Host "Killing PID $pid"
taskkill /PID $pid /F