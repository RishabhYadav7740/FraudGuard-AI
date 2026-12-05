$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
& (Join-Path $root '.venv/Scripts/python.exe') (Join-Path $PSScriptRoot 'manage.py') stop
if ($LASTEXITCODE) { throw 'FraudGuard shutdown failed. See logs.' }
