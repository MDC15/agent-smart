#!/usr/bin/env bash
# uninstall.sh - Remove SMART only, keeping every other MCP server and config.
#
#   curl -fsSL https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/uninstall.sh | bash
#   curl -fsSL .../uninstall.sh | bash -s -- --purge   # also uninstall the package
set -euo pipefail

PURGE=false
for arg in "$@"; do
  case "$arg" in
    --purge) PURGE=true ;;
  esac
done

if command -v python3 >/dev/null 2>&1; then
  PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON="python"
else
  echo "Python not found; nothing to uninstall." >&2
  exit 0
fi

echo "==> SMART Plugin Pack - uninstalling"
echo "Only the 'smart' entry is removed. Other servers and config are untouched."

if ! "$PYTHON" -m smart_plugin.cli uninstall; then
  echo "smart-plugin-pack is not installed (or was already removed)."
fi

if [ "$PURGE" = true ]; then
  echo "==> Removing the Python package"
  "$PYTHON" -m pip uninstall -y smart-plugin-pack || true
fi

echo "Done. Reopen your AI apps for the change to take effect."
