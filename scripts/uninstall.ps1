# uninstall.ps1 - Remove SMART only, keeping every other MCP server and config.
#
#   irm https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/uninstall.ps1 | iex
#   # Set $env:SMART_PURGE = "1" (or pass --purge) to also remove the package.
$ErrorActionPreference = "Stop"

$SmartHome = if ($env:SMART_HOME) { $env:SMART_HOME } else { Join-Path $env:LOCALAPPDATA "smart-plugin-pack" }
$Venv = Join-Path $SmartHome "venv"
$VenvPython = Join-Path $Venv "Scripts\python.exe"
$BinDir = if ($env:SMART_BIN_DIR) { $env:SMART_BIN_DIR } else { Join-Path $env:USERPROFILE ".local\bin" }
$Purge = ($args -contains "--purge") -or ($env:SMART_PURGE -eq "1")

function Write-Info([string]$Message) {
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Write-Warn([string]$Message) {
    Write-Host "warning: $Message" -ForegroundColor Yellow
}

$Python = if (Test-Path $VenvPython) {
    $VenvPython
}
else {
    $PythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($PythonCommand) { $PythonCommand.Source } else { $null }
}

Write-Info "SMART Plugin Pack - uninstalling"
Write-Host "Only the 'smart' entry is removed. Other servers and config are untouched." -ForegroundColor Yellow

if ($Python) {
    & $Python -m smart_plugin.cli uninstall
    if ($LASTEXITCODE -ne 0) {
        Write-Warn "smart-plugin-pack is not installed (or was already removed)."
    }
}
else {
    Write-Warn "Python not found; skipping client configuration cleanup."
}

if ($Purge) {
    Write-Info "Removing the package, virtual environment and wrappers"

    # The package may also have been installed globally with pip.
    $GlobalPython = Get-Command python -ErrorAction SilentlyContinue
    if ($GlobalPython) {
        & $GlobalPython.Source -m pip uninstall -y smart-plugin-pack *> $null
    }

    foreach ($Name in @("smart", "smart-mcp")) {
        $Target = Join-Path $BinDir "$Name.cmd"
        if (Test-Path $Target) {
            $Content = Get-Content -Raw $Target
            if ($Content -match "smart-plugin-pack managed wrapper") {
                Remove-Item $Target -Force
            }
        }
    }

    if (Test-Path $Venv) {
        Remove-Item -Recurse -Force $Venv
    }
    if ((Test-Path $SmartHome) -and -not (Get-ChildItem $SmartHome -Force)) {
        Remove-Item $SmartHome -Force
    }
    Write-Host "Removed $SmartHome and command wrappers in $BinDir."
}
else {
    Write-Host "The package is still installed in $Venv."
    Write-Host "To remove it too, set `$env:SMART_PURGE = `"1`" and rerun."
}

Write-Host "Done. Reopen your AI apps for the change to take effect." -ForegroundColor Green
