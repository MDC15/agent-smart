#!/usr/bin/env bash
# install.sh - 1 lenh cai SMART Plugin Pack
# curl -fsSL https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/smart-plugin-pack/main/install.sh | bash
set -e
REPO="YOUR_GITHUB_USERNAME/smart-plugin-pack"
echo "== SMART Plugin Pack - Installing =="

# 1. Kiem tra python
if ! command -v python3 >/dev/null 2>&1; then
  echo "Can python3. Cai python3 truoc."
  exit 1
fi

# 2. Cai package tu GitHub (luon lay ban moi nhat)
echo "[1/3] Cai package..."
pip3 install --upgrade "git+https://github.com/${REPO}.git" || pip3 install --upgrade smart-plugin-pack || {
  echo "pip install that bai, thu cai tu source..."
  TMP=$(mktemp -d)
  git clone "https://github.com/${REPO}.git" "$TMP" || curl -fsSL "https://github.com/${REPO}/archive/main.zip" -o "$TMP.zip"
  cd "$TMP" 2>/dev/null || true
  pip3 install .
  cd /
}

# 3. Chay auto-installer: tu ghi config vao moi AI app
echo "[2/3] Tu cau hinh vao moi AI Agent..."
python3 -m smart_plugin.installer || smart install || true

echo "[3/3] Kiem tra..."
smart doctor || python3 -m smart_plugin.cli doctor || true

echo ""
echo "Xong! Thu:"
echo "  smart test"
echo "  smart doctor"
echo "Mo lai Claude Code / Cursor / VS Code la thay server 'smart'."
