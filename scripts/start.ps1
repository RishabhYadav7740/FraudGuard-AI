param([switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv/Scripts/python.exe'
if (-not (Test-Path $python) -or -not (Test-Path "$root/frontend/node_modules/webpack/bin/webpack.js") -or -not (Test-Path "$root/models/fraud_pipeline.pkl")) {
    & (Join-Path $PSScriptRoot 'setup.ps1')
}
$arguments = @((Join-Path $PSScriptRoot 'manage.py'), 'start')
if ($NoBrowser) { $arguments += '--no-browser' }
& $python @arguments
if ($LASTEXITCODE) { throw 'FraudGuard startup failed. See logs.' }
