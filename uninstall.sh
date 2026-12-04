#!/usr/bin/env bash
# uninstall.sh - Go SMART khoi moi AI Agent + go package
# curl -fsSL https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/smart-plugin-pack/main/uninstall.sh | bash
set -e
echo "== SMART Plugin Pack - Uninstall =="
echo "Chi go key 'smart', GIU NGUYEN cac server / config khac cua ban."
python3 -m smart_plugin.installer 2>/dev/null || true
python3 -m smart_plugin.cli uninstall || smart uninstall || true
echo ""
echo "De go luon package, chay:"
echo "  pip uninstall -y smart-plugin-pack"
echo "Hoac 1 lenh go sach:"
echo "  curl -fsSL https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/smart-plugin-pack/main/uninstall.sh | bash -s -- --purge"
if [ "$1" = "--purge" ]; then
  pip3 uninstall -y smart-plugin-pack || true
  echo "Da go package."
fi
echo "Xong. Mo lai app de ap dung."
