# uninstall.ps1 - Windows go SMART
# irm https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/smart-plugin-pack/main/uninstall.ps1 | iex
Write-Host "== SMART Plugin Pack - Uninstall ==" -ForegroundColor Cyan
Write-Host "Chi go key 'smart', GIU NGUYEN cac server khac." -ForegroundColor Yellow
python -m smart_plugin.cli uninstall
if ($args -contains "--purge") {
  python -m pip uninstall -y smart-plugin-pack
}
Write-Host "Xong. Mo lai app de ap dung." -ForegroundColor Green
