$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) { throw "Run .\setup.ps1 first." }
& $python (Join-Path $PSScriptRoot "aura_desktop.py")
exit $LASTEXITCODE
