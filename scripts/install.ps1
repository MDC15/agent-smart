# install.ps1 - One-command installer for SMART Plugin Pack on Windows.
#
#   irm https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/install.ps1 | iex
#
# The package is installed into a private virtual environment, so it does not
# modify the system Python. Environment overrides:
#   SMART_REPO          owner/name of the GitHub repository
#   SMART_HOME          data directory (default: %LOCALAPPDATA%\smart-plugin-pack)
#   SMART_BIN_DIR       wrapper directory (default: %USERPROFILE%\.local\bin)
#   SMART_PACKAGE_SPEC  custom pip requirement (path, wheel, URL, ...)
$ErrorActionPreference = "Stop"

$Repo = if ($env:SMART_REPO) { $env:SMART_REPO } else { "MDC15/agent-smart" }
$Package = "smart-plugin-pack"
$SmartHome = if ($env:SMART_HOME) { $env:SMART_HOME } else { Join-Path $env:LOCALAPPDATA "smart-plugin-pack" }
$Venv = Join-Path $SmartHome "venv"
$VenvPython = Join-Path $Venv "Scripts\python.exe"
$BinDir = if ($env:SMART_BIN_DIR) { $env:SMART_BIN_DIR } else { Join-Path $env:USERPROFILE ".local\bin" }
$PackageSpec = $env:SMART_PACKAGE_SPEC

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

& $Python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)"
if ($LASTEXITCODE -ne 0) {
    Write-Host "Python 3.9+ is required. Found: $(& $Python --version)" -ForegroundColor Red
    exit 1
}

function Install-SmartPackage([string[]]$Specs) {
    & $VenvPython -m pip install --upgrade --disable-pip-version-check @Specs
    if ($LASTEXITCODE -ne 0) {
        throw "pip install failed: $($Specs -join ' ')"
    }
}

function Write-Wrapper([string]$Name, [string]$Module) {
    New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
    $Target = Join-Path $BinDir "$Name.cmd"

    if (Test-Path $Target) {
        $Existing = Get-Content -Raw $Target
        if ($Existing -notmatch "smart-plugin-pack managed wrapper") {
            $Backup = "$Target.bak.$(Get-Date -Format 'yyyyMMddHHmmss')"
            Move-Item $Target $Backup
            Write-Warn "Existing $Target backed up to $Backup"
        }
    }

    $Content = @"
@echo off
rem smart-plugin-pack managed wrapper
"$VenvPython" -m $Module %*
"@
    Set-Content -Path $Target -Value $Content -Encoding ASCII
}

Write-Info "SMART Plugin Pack - installing"
Write-Info "[1/4] Preparing an isolated virtual environment"
New-Item -ItemType Directory -Force -Path $SmartHome | Out-Null

if (-not (Test-Path $VenvPython)) {
    if (Test-Path $Venv) {
        Remove-Item -Recurse -Force $Venv
    }
    & $Python -m venv $Venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Could not create a virtual environment at $Venv." -ForegroundColor Red
        Write-Host "Repair your Python installation and try again." -ForegroundColor Red
        exit 1
    }
}
else {
    Write-Info "Reusing $Venv"
}

& $VenvPython -m pip --version *> $null
if ($LASTEXITCODE -ne 0) {
    & $VenvPython -m ensurepip --upgrade
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Could not bootstrap pip in $Venv." -ForegroundColor Red
        exit 1
    }
}

& $VenvPython -m pip install --upgrade pip --quiet --disable-pip-version-check
if ($LASTEXITCODE -ne 0) {
    Write-Warn "pip upgrade skipped"
}

Write-Info "[2/4] Installing the Python package"
if ($PackageSpec) {
    Install-SmartPackage @($PackageSpec)
}
else {
    try {
        Install-SmartPackage @("git+https://github.com/$Repo.git")
    }
    catch {
        Write-Warn "Git install failed, trying PyPI"
        try {
            Install-SmartPackage @($Package)
        }
        catch {
            Write-Warn "PyPI install failed, installing from the GitHub archive"
            $Archive = Join-Path $env:TEMP "smart-plugin-pack.zip"
            Invoke-WebRequest "https://github.com/$Repo/archive/refs/heads/main.zip" -OutFile $Archive
            Install-SmartPackage @($Archive)
        }
    }
}

Write-Info "[3/4] Creating command wrappers"
Write-Wrapper "smart" "smart_plugin.cli"
Write-Wrapper "smart-mcp" "smart_plugin.mcp_server"

$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
if (-not (($UserPath -split ";") -contains $BinDir)) {
    Write-Warn "$BinDir is not on your PATH."
    Write-Warn "Add this folder to your user PATH: $BinDir"
}

Write-Info "[4/4] Registering the MCP server and checking the installation"
& $VenvPython -m smart_plugin.installer
if ($LASTEXITCODE -ne 0) {
    Write-Warn "config registration finished with warnings"
}
& $VenvPython -m smart_plugin.cli doctor

Write-Host ""
Write-Host "Done. Files live in: $Venv" -ForegroundColor Green
Write-Host "Commands:"
Write-Host "  $(Join-Path $BinDir 'smart.cmd') test"
Write-Host "  $(Join-Path $BinDir 'smart.cmd') doctor"
Write-Host "Reopen Claude Code / Cursor / VS Code and the 'smart' MCP server will be available."
