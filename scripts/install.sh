#!/usr/bin/env bash
# install.sh - One-command installer for SMART Plugin Pack.
#
#   curl -fsSL https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/install.sh | bash
#
# The package is installed into a private virtual environment so it works on
# PEP 668 "externally managed" Pythons (Homebrew, Debian, Ubuntu, ...) without
# touching the system interpreter.
#
# Environment overrides:
#   SMART_REPO          owner/name of the GitHub repository
#   SMART_HOME          data directory (default: $XDG_DATA_HOME/smart-plugin-pack)
#   SMART_BIN_DIR       wrapper directory (default: ~/.local/bin)
#   SMART_PACKAGE_SPEC  custom pip requirement (path, wheel, URL, ...)
set -euo pipefail

REPO="${SMART_REPO:-MDC15/agent-smart}"
PIP_PACKAGE="smart-plugin-pack"
SMART_HOME="${SMART_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/smart-plugin-pack}"
VENV_DIR="$SMART_HOME/venv"
VENV_PYTHON="$VENV_DIR/bin/python"
BIN_DIR="${SMART_BIN_DIR:-$HOME/.local/bin}"
PACKAGE_SPEC="${SMART_PACKAGE_SPEC:-}"

info() { printf '==> %s\n' "$*"; }
warn() { printf 'warning: %s\n' "$*" >&2; }

find_python() {
  local candidate
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1 &&
      "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 1
}

install_package() {
  "$VENV_PYTHON" -m pip install --upgrade --disable-pip-version-check "$@"
}

write_wrapper() {
  local name="$1" module="$2" target backup
  target="$BIN_DIR/$name"
  mkdir -p "$BIN_DIR"

  if [ -e "$target" ] && ! grep -q "smart-plugin-pack managed wrapper" "$target" 2>/dev/null; then
    backup="$target.bak.$(date +%s)"
    mv "$target" "$backup"
    warn "Existing $target backed up to $backup"
  fi

  cat >"$target" <<EOF
#!/usr/bin/env sh
# smart-plugin-pack managed wrapper
exec "$VENV_PYTHON" -m $module "\$@"
EOF
  chmod +x "$target"
}

if ! PYTHON="$(find_python)"; then
  echo "Python 3.9 or newer is required. Install it from https://python.org and try again." >&2
  exit 1
fi

info "SMART Plugin Pack - installing"
info "[1/4] Preparing an isolated virtual environment"
mkdir -p "$SMART_HOME"

if [ -x "$VENV_PYTHON" ]; then
  info "Reusing $VENV_DIR"
else
  rm -rf "$VENV_DIR"
  if ! "$PYTHON" -m venv "$VENV_DIR"; then
    if command -v virtualenv >/dev/null 2>&1; then
      warn "python -m venv failed, trying virtualenv"
      virtualenv "$VENV_DIR"
    else
      echo "" >&2
      echo "Could not create a virtual environment with $PYTHON." >&2
      echo "Install the venv module for your Python, then run this installer again." >&2
      echo "  Debian/Ubuntu: sudo apt install python3-venv" >&2
      echo "  Fedora:        sudo dnf install python3-virtualenv" >&2
      echo "  macOS:         brew install python" >&2
      exit 1
    fi
  fi
fi

if ! "$VENV_PYTHON" -m pip --version >/dev/null 2>&1; then
  "$VENV_PYTHON" -m ensurepip --upgrade
fi
"$VENV_PYTHON" -m pip install --upgrade pip --quiet --disable-pip-version-check ||
  warn "pip upgrade skipped"

info "[2/4] Installing the Python package"
installed=false
if [ -n "$PACKAGE_SPEC" ]; then
  install_package "$PACKAGE_SPEC" && installed=true
elif install_package "git+https://github.com/${REPO}.git"; then
  installed=true
else
  warn "Git install failed, trying PyPI"
  if install_package "$PIP_PACKAGE"; then
    installed=true
  else
    warn "PyPI install failed, installing from the GitHub archive"
    TMP_DIR="$(mktemp -d)"
    trap 'rm -rf "$TMP_DIR"' EXIT
    ARCHIVE="$TMP_DIR/smart-plugin-pack.zip"
    curl -fsSL "https://github.com/${REPO}/archive/refs/heads/main.zip" -o "$ARCHIVE"
    if install_package "$ARCHIVE"; then
      installed=true
    fi
  fi
fi

if [ "$installed" != true ]; then
  echo "Could not install smart-plugin-pack. Check your network and try again." >&2
  exit 1
fi

info "[3/4] Creating command wrappers"
write_wrapper "smart" "smart_plugin.cli"
write_wrapper "smart-mcp" "smart_plugin.mcp_server"

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *)
    warn "$BIN_DIR is not on your PATH."
    warn "Add this to your shell profile: export PATH=\"$BIN_DIR:\$PATH\""
    ;;
esac

info "[4/4] Registering the MCP server and checking the installation"
"$VENV_PYTHON" -m smart_plugin.installer || warn "config registration finished with warnings"
"$VENV_PYTHON" -m smart_plugin.cli doctor || true

cat <<EOF

Done. Files live in: $VENV_DIR

Commands:
  $BIN_DIR/smart test
  $BIN_DIR/smart doctor

If the command is not found, add this to your shell profile and reopen it:
  export PATH="$BIN_DIR:\$PATH"

Reopen Claude Code / Cursor / VS Code and the "smart" MCP server will be available.
EOF
