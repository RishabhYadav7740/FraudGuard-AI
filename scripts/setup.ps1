$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
New-Item -ItemType Directory -Force .cache/tmp, logs | Out-Null
$env:TEMP = Join-Path $root '.cache/tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $root '.cache/pip'
$env:MPLCONFIGDIR = Join-Path $root '.cache/matplotlib'
$env:NUMBA_CACHE_DIR = Join-Path $root '.cache/numba'
$env:npm_config_cache = Join-Path $root '.cache/npm'
if (-not (Test-Path .venv/Scripts/python.exe)) {
    python -m venv .venv
    if ($LASTEXITCODE) { throw 'Could not create Python virtual environment' }
}
$python = Join-Path $root '.venv/Scripts/python.exe'
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw 'Python package installation failed' }
if (-not (Test-Path data/raw/fraud.csv)) {
    & $python scripts/download_dataset.py
    if ($LASTEXITCODE) { throw 'PaySim download failed' }
}
if (-not (Test-Path models/fraud_pipeline.pkl) -or -not (Test-Path data/samples/simulation.csv)) {
    & $python -m ml.train
    if ($LASTEXITCODE) { throw 'Training failed' }
}
Push-Location frontend
try {
    if (Get-Command npm.cmd -ErrorAction SilentlyContinue) {
        npm.cmd ci
    } else {
        if (-not (Test-Path ../.cache/package/bin/npm-cli.js)) {
            curl.exe -fL 'https://registry.npmjs.org/npm/-/npm-11.10.1.tgz' -o ../.cache/npm.tgz
            if ($LASTEXITCODE) { throw 'Could not download project-local npm' }
            tar -xf ../.cache/npm.tgz -C ../.cache
            if ($LASTEXITCODE) { throw 'Could not extract project-local npm' }
        }
        if (Test-Path ../.cache/node.exe) {
            & ../.cache/node.exe ../.cache/package/bin/npm-cli.js ci
        } else {
            node ../.cache/package/bin/npm-cli.js ci
        }
    }
    if ($LASTEXITCODE) { throw 'Frontend package installation failed' }
} finally { Pop-Location }


