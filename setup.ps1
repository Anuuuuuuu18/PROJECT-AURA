$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host ""
Write-Host "  AURA · Environment setup" -ForegroundColor Magenta
Write-Host "  ------------------------"

$python = Get-Command py -ErrorAction SilentlyContinue
if ($python) {
    & py -3.11 --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        & py -3.11 -m venv .venv
    } else {
        & py -3 -m venv .venv
    }
} else {
    & python -m venv .venv
}
if ($LASTEXITCODE -ne 0) { throw "Could not create .venv. Install Python 3.10–3.12 and try again." }

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }
& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed. Check the Python version and internet connection." }

Write-Host ""
& $venvPython -m pip install "PySide6>=6.7,<7"`nif ($LASTEXITCODE -ne 0) { throw "Desktop interface installation failed." }`n`nWrite-Host "Setup complete. Checking AURA..." -ForegroundColor Green
& $venvPython aura_doctor.py
if ($LASTEXITCODE -ne 0) {
    Write-Warning "Setup finished, but one or more checks need attention. Read the diagnostics above."
    exit $LASTEXITCODE
}
Write-Host ""
Write-Host "Next: run .\start_aura.ps1 for safe dry-run mode." -ForegroundColor Green
