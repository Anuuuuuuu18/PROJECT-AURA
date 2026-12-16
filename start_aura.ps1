param(
    [switch]$Live,
    [switch]$NoVoice,
    [switch]$OpenAI,
    [int]$Camera = 0
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    throw "AURA environment not found. Run .\setup.ps1 first."
}

$arguments = @("aura_controls.py", "--camera", "$Camera")
if ($Live) { $arguments += "--live" }
if ($NoVoice) { $arguments += "--no-voice" }
if ($OpenAI) { $arguments += "--openai" }

Write-Host "Starting AURA $(if ($Live) { 'LIVE CONTROL' } else { 'SAFE DRY-RUN' })" -ForegroundColor Magenta
if (-not $Live) { Write-Host "Mouse and keyboard will not be controlled." -ForegroundColor Green }
& $python @arguments
exit $LASTEXITCODE
