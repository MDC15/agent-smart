#!/usr/bin/env bash
# install.sh - One-command installer for SMART Plugin Pack.
#
#   curl -fsSL https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/install.sh | bash
#
# Override the repository with SMART_REPO=owner/name if you use a fork.
set -euo pipefail

REPO="${SMART_REPO:-MDC15/agent-smart}"
PIP_PACKAGE="smart-plugin-pack"

info() { printf '==> %s\n' "$*"; }
warn() { printf 'warning: %s\n' "$*" >&2; }

if command -v python3 >/dev/null 2>&1; then
  PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON="python"
else
  echo "Python 3.9+ is required. Install it from https://python.org and try again." >&2
  exit 1
fi

info "SMART Plugin Pack - installing"

pip_install() {
  # Try a normal install first, then a user install for locked-down machines.
  "$PYTHON" -m pip install --upgrade "$@" ||
    "$PYTHON" -m pip install --upgrade --user "$@"
}

info "[1/3] Installing Python package"
if ! pip_install "git+https://github.com/${REPO}.git"; then
  warn "Git install failed, trying PyPI"
  if ! pip_install "$PIP_PACKAGE"; then
    warn "PyPI install failed, installing from GitHub archive"
    TMP_DIR="$(mktemp -d)"
    trap 'rm -rf "$TMP_DIR"' EXIT
    ARCHIVE="$TMP_DIR/smart-plugin-pack.zip"
    curl -fsSL "https://github.com/${REPO}/archive/refs/heads/main.zip" -o "$ARCHIVE"
    pip_install "$ARCHIVE"
  fi
fi

info "[2/3] Registering the MCP server in supported AI apps"
"$PYTHON" -m smart_plugin.installer || warn "config registration finished with warnings"

info "[3/3] Checking installation"
"$PYTHON" -m smart_plugin.cli doctor || true

cat <<'EOF'

Done. Next steps:
  smart test
  smart doctor

Reopen Claude Code / Cursor / VS Code and the "smart" MCP server will be available.
EOF
