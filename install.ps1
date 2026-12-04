# install.ps1 - Windows 1 lenh cai SMART Plugin Pack
# irm https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/smart-plugin-pack/main/install.ps1 | iex
$ErrorActionPreference = "Stop"
$Repo = "YOUR_GITHUB_USERNAME/smart-plugin-pack"
Write-Host "== SMART Plugin Pack - Installing ==" -ForegroundColor Cyan

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  Write-Host "Can python. Cai tu https://python.org" -ForegroundColor Red
  exit 1
}
Write-Host "[1/3] Cai package..."
python -m pip install --upgrade "git+https://github.com/$Repo.git"
Write-Host "[2/3] Tu cau hinh vao moi AI Agent..."
python -m smart_plugin.installer
Write-Host "[3/3] Kiem tra..."
smart doctor
Write-Host ""
Write-Host "Xong! Thu: smart test" -ForegroundColor Green
