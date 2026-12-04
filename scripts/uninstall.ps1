# uninstall.ps1 - Remove SMART only, keeping every other MCP server and config.
#
#   irm https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/uninstall.ps1 | iex
#   # To also remove the package, set $env:SMART_PURGE = "1" before running.
$ErrorActionPreference = "Stop"

function Write-Info([string]$Message) {
    Write-Host "==> $Message" -ForegroundColor Cyan
}

$PythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCommand) {
    Write-Host "Python not found; nothing to uninstall." -ForegroundColor Yellow
    exit 0
}
$Python = $PythonCommand.Source

Write-Info "SMART Plugin Pack - uninstalling"
Write-Host "Only the 'smart' entry is removed. Other servers and config are untouched." -ForegroundColor Yellow

& $Python -m smart_plugin.cli uninstall
if ($LASTEXITCODE -ne 0) {
    Write-Host "smart-plugin-pack is not installed (or was already removed)." -ForegroundColor Yellow
}

if (($args -contains "--purge") -or ($env:SMART_PURGE -eq "1")) {
    Write-Info "Removing the Python package"
    & $Python -m pip uninstall -y smart-plugin-pack
}

Write-Host "Done. Reopen your AI apps for the change to take effect." -ForegroundColor Green
