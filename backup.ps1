Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ROOT = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ROOT

$db = Join-Path $ROOT "erp.db"
if ($env:ERP_DB) { $db = $env:ERP_DB }

if (!(Test-Path $db)) { throw "DB not found: $db" }

$dir = Join-Path $ROOT "backup"
New-Item -ItemType Directory -Force -Path $dir | Out-Null

$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$dst = Join-Path $dir ("erp.db_" + $ts + ".bak")

Copy-Item -Path $db -Destination $dst -Force

Write-Host "Backup created: $dst"