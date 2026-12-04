# install.ps1 - One-command installer for SMART Plugin Pack on Windows.
#
#   irm https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/install.ps1 | iex
#
# Override the repository by setting $env:SMART_REPO = "owner/name" first.
$ErrorActionPreference = "Stop"

$Repo = if ($env:SMART_REPO) { $env:SMART_REPO } else { "MDC15/agent-smart" }
$Package = "smart-plugin-pack"

function Write-Info([string]$Message) {
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Write-Warn([string]$Message) {
    Write-Host "warning: $Message" -ForegroundColor Yellow
}

$PythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCommand) {
    Write-Host "Python 3.9+ is required. Install it from https://python.org and try again." -ForegroundColor Red
    exit 1
}
$Python = $PythonCommand.Source

function Invoke-PipInstall([string[]]$PipArgs) {
    & $Python -m pip install --upgrade @PipArgs
    if ($LASTEXITCODE -ne 0) {
        throw "pip install failed: $($PipArgs -join ' ')"
    }
}

Write-Info "SMART Plugin Pack - installing"

Write-Info "[1/3] Installing Python package"
try {
    Invoke-PipInstall @("git+https://github.com/$Repo.git")
}
catch {
    Write-Warn "Git install failed, trying PyPI"
    try {
        Invoke-PipInstall @($Package)
    }
    catch {
        Write-Warn "PyPI install failed, installing from GitHub archive"
        $Archive = Join-Path $env:TEMP "smart-plugin-pack.zip"
        Invoke-WebRequest "https://github.com/$Repo/archive/refs/heads/main.zip" -OutFile $Archive
        Invoke-PipInstall @($Archive)
    }
}

Write-Info "[2/3] Registering the MCP server in supported AI apps"
& $Python -m smart_plugin.installer
if ($LASTEXITCODE -ne 0) {
    Write-Warn "config registration finished with warnings"
}

Write-Info "[3/3] Checking installation"
& $Python -m smart_plugin.cli doctor

Write-Host ""
Write-Host "Done. Next steps:" -ForegroundColor Green
Write-Host "  smart test"
Write-Host "  smart doctor"
Write-Host "Reopen Claude Code / Cursor / VS Code and the 'smart' MCP server will be available."
