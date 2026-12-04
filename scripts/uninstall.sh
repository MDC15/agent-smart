#!/usr/bin/env bash
# uninstall.sh - Remove SMART only, keeping every other MCP server and config.
#
#   curl -fsSL https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/uninstall.sh | bash
#   curl -fsSL .../uninstall.sh | bash -s -- --purge   # also remove package + venv
set -euo pipefail

PURGE=false
for arg in "$@"; do
  case "$arg" in
    --purge) PURGE=true ;;
  esac
done

SMART_HOME="${SMART_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/smart-plugin-pack}"
VENV_DIR="$SMART_HOME/venv"
VENV_PYTHON="$VENV_DIR/bin/python"
BIN_DIR="${SMART_BIN_DIR:-$HOME/.local/bin}"

info() { printf '==> %s\n' "$*"; }

find_python() {
  local candidate
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 1
}

if [ -x "$VENV_PYTHON" ]; then
  PYTHON="$VENV_PYTHON"
elif ! PYTHON="$(find_python)"; then
  PYTHON=""
fi

echo "==> SMART Plugin Pack - uninstalling"
echo "Only the 'smart' entry is removed. Other servers and config are untouched."

if [ -n "$PYTHON" ]; then
  if ! "$PYTHON" -m smart_plugin.cli uninstall; then
    echo "smart-plugin-pack is not installed (or was already removed)."
  fi
else
  echo "Python not found; skipping client configuration cleanup."
fi

if [ "$PURGE" = true ]; then
  info "Removing the package, virtual environment and wrappers"

  # Package may also have been installed globally with pip.
  if GLOBAL_PYTHON="$(find_python)"; then
    "$GLOBAL_PYTHON" -m pip uninstall -y smart-plugin-pack >/dev/null 2>&1 || true
  fi

  for name in smart smart-mcp; do
    target="$BIN_DIR/$name"
    if [ -f "$target" ] && grep -q "smart-plugin-pack managed wrapper" "$target" 2>/dev/null; then
      rm -f "$target"
    fi
  done

  rm -rf "$VENV_DIR"
  rmdir "$SMART_HOME" 2>/dev/null || true
  echo "Removed $SMART_HOME and command wrappers in $BIN_DIR."
else
  echo "The package is still installed in $VENV_DIR."
  echo "To remove it too, rerun with: --purge"
fi

echo "Done. Reopen your AI apps for the change to take effect."
