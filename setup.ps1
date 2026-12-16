$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host ""
Write-Host "  AURA | Environment setup" -ForegroundColor Magenta
Write-Host "  ------------------------"

# MediaPipe is most reliable on supported CPython releases. Do not silently
# create an environment with an unsupported newest Python installation.
$pythonLauncher = Get-Command py -ErrorAction SilentlyContinue
$pythonExe = $null
if ($pythonLauncher) {
    foreach ($version in @("3.11", "3.12", "3.10")) {
        & py "-$version" --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            $pythonExe = "py"
            $pythonArgs = @("-$version")
            break
        }
    }
}
if (-not $pythonExe) {
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCmd) {
        $versionText = & python --version 2>&1
        if ($versionText -match "Python 3\.(10|11|12)\.") {
            $pythonExe = "python"
            $pythonArgs = @()
        }
    }
}
if (-not $pythonExe) {
    throw "Install Python 3.10, 3.11, or 3.12 (64-bit), then run setup.ps1 again."
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    & $pythonExe @pythonArgs -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Could not create .venv." }
}
$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed." }

& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed. Check Python compatibility and internet access." }

Write-Host ""
Write-Host "Checking AURA installation..." -ForegroundColor Cyan
& $venvPython aura_doctor.py
if ($LASTEXITCODE -ne 0) {
    Write-Warning "Setup completed with checks needing attention. Review the diagnostics above."
    exit $LASTEXITCODE
}
Write-Host ""
Write-Host "Setup complete. Launch the desktop companion with .\aura_desktop.ps1" -ForegroundColor Green
