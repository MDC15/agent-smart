"""Register the SMART MCP server in every supported AI client.

The installer only adds/replaces the ``smart`` entry. It never removes or
rewrites other servers, and it refuses to overwrite a config file it cannot
parse (for example malformed JSON), so a user's settings are never lost.
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
from typing import Callable, NamedTuple

HOME = pathlib.Path.home()
SMART_KEY = "smart"
MODULE = "smart_plugin.mcp_server"


class Target(NamedTuple):
    name: str
    path: pathlib.Path
    merge: Callable[[pathlib.Path], tuple[bool, str]]
    remove: Callable[[pathlib.Path], tuple[bool, str]]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def smart_server_entry() -> dict:
    """Generic MCP entry: use the current interpreter, no absolute project path."""
    return {"command": sys.executable, "args": ["-m", MODULE], "env": {}}


def _strip_jsonc(text: str) -> str:
    """Remove // and /* */ comments plus trailing commas, preserving strings."""
    out: list[str] = []
    i, n = 0, len(text)
    in_string = escaped = False

    while i < n:
        char = text[i]
        if in_string:
            out.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            i += 1
            continue

        if char == '"':
            in_string = True
            out.append(char)
            i += 1
            continue

        if char == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] not in "\r\n":
                i += 1
            continue

        if char == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue

        out.append(char)
        i += 1

    cleaned = "".join(out)

    # Drop trailing commas before } or ].
    result: list[str] = []
    i, n = 0, len(cleaned)
    in_string = escaped = False
    while i < n:
        char = cleaned[i]
        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            i += 1
            continue

        if char == '"':
            in_string = True
            result.append(char)
            i += 1
            continue

        if char == ",":
            j = i + 1
            while j < n and cleaned[j] in " \t\r\n":
                j += 1
            if j < n and cleaned[j] in "]}":
                i += 1
                continue

        result.append(char)
        i += 1

    return "".join(result)


def _read_json_object(path: pathlib.Path) -> dict:
    """Read a JSON/JSONC object. Raises instead of silently discarding content."""
    if not path.exists():
        return {}

    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return {}

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = json.loads(_strip_jsonc(text))

    if not isinstance(data, dict):
        raise ValueError("top-level JSON value is not an object")
    return data


def _write_json(path: pathlib.Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _result(path: pathlib.Path) -> tuple[bool, str]:
    return True, str(path)


def _failure(path: pathlib.Path, error: Exception) -> tuple[bool, str]:
    return False, f"{path}: {error}"


# ---------------------------------------------------------------------------
# Merge / remove implementations
# ---------------------------------------------------------------------------
def merge_mcp_config(path: pathlib.Path) -> tuple[bool, str]:
    """{"mcpServers": {"smart": {...}}} — Claude Code, Cursor, Windsurf, ..."""
    try:
        data = _read_json_object(path)
        servers = data.get("mcpServers")
        if not isinstance(servers, dict):
            servers = {}
        servers[SMART_KEY] = smart_server_entry()
        data["mcpServers"] = servers
        _write_json(path, data)
        return _result(path)
    except Exception as error:  # noqa: BLE001 - report, never crash the installer
        return _failure(path, error)


def remove_mcp_config(path: pathlib.Path) -> tuple[bool, str]:
    if not path.exists():
        return True, f"{path} (not present)"
    try:
        data = _read_json_object(path)
        servers = data.get("mcpServers")
        if isinstance(servers, dict) and SMART_KEY in servers:
            del servers[SMART_KEY]
            _write_json(path, data)
            return True, f"{path} (removed)"
        return True, f"{path} (no smart entry)"
    except Exception as error:  # noqa: BLE001
        return _failure(path, error)


def merge_vscode_settings(path: pathlib.Path) -> tuple[bool, str]:
    """VS Code settings.json uses {"mcp": {"servers": {...}}}."""
    try:
        data = _read_json_object(path)
        mcp = data.get("mcp")
        if not isinstance(mcp, dict):
            mcp = {}
        servers = mcp.get("servers")
        if not isinstance(servers, dict):
            servers = {}
        servers[SMART_KEY] = smart_server_entry()
        mcp["servers"] = servers
        data["mcp"] = mcp
        _write_json(path, data)
        return _result(path)
    except Exception as error:  # noqa: BLE001
        return _failure(path, error)


def remove_vscode_settings(path: pathlib.Path) -> tuple[bool, str]:
    if not path.exists():
        return True, f"{path} (not present)"
    try:
        data = _read_json_object(path)
        mcp = data.get("mcp")
        servers = mcp.get("servers") if isinstance(mcp, dict) else None
        if isinstance(servers, dict) and SMART_KEY in servers:
            del servers[SMART_KEY]
            _write_json(path, data)
            return True, f"{path} (removed)"
        return True, f"{path} (no smart entry)"
    except Exception as error:  # noqa: BLE001
        return _failure(path, error)


def merge_codex_config(path: pathlib.Path) -> tuple[bool, str]:
    """Codex uses TOML: append [mcp_servers.smart] once."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if "[mcp_servers.smart]" in text:
            return True, f"{path} (already present)"

        if text and not text.endswith("\n"):
            text += "\n"
        command = json.dumps(sys.executable)
        args = json.dumps(["-m", MODULE])
        text += f"\n[mcp_servers.smart]\ncommand = {command}\nargs = {args}\n"
        path.write_text(text, encoding="utf-8")
        return _result(path)
    except Exception as error:  # noqa: BLE001
        return _failure(path, error)


def remove_codex_config(path: pathlib.Path) -> tuple[bool, str]:
    if not path.exists():
        return True, f"{path} (not present)"
    try:
        text = path.read_text(encoding="utf-8")
        if "[mcp_servers.smart]" not in text:
            return True, f"{path} (no smart entry)"

        kept: list[str] = []
        skipping = False
        for line in text.splitlines(keepends=True):
            stripped = line.strip()
            if stripped == "[mcp_servers.smart]":
                skipping = True
                continue
            if skipping and stripped.startswith("[") and stripped.endswith("]"):
                skipping = False
            if not skipping:
                kept.append(line)

        path.write_text("".join(kept), encoding="utf-8")
        return True, f"{path} (removed)"
    except Exception as error:  # noqa: BLE001
        return _failure(path, error)


def merge_opencode_config(path: pathlib.Path) -> tuple[bool, str]:
    """OpenCode uses {"mcp": {"smart": {"type": "local", "command": [...]}}}."""
    try:
        data = _read_json_object(path)
        mcp = data.get("mcp")
        if not isinstance(mcp, dict):
            mcp = {}
        mcp[SMART_KEY] = {
            "type": "local",
            "command": [sys.executable, "-m", MODULE],
            "enabled": True,
        }
        data["mcp"] = mcp
        _write_json(path, data)
        return _result(path)
    except Exception as error:  # noqa: BLE001
        return _failure(path, error)


def remove_opencode_config(path: pathlib.Path) -> tuple[bool, str]:
    if not path.exists():
        return True, f"{path} (not present)"
    try:
        data = _read_json_object(path)
        mcp = data.get("mcp")
        if isinstance(mcp, dict) and SMART_KEY in mcp:
            del mcp[SMART_KEY]
            _write_json(path, data)
            return True, f"{path} (removed)"
        return True, f"{path} (no smart entry)"
    except Exception as error:  # noqa: BLE001
        return _failure(path, error)


# ---------------------------------------------------------------------------
# Targets
# ---------------------------------------------------------------------------
def get_targets() -> list[Target]:
    targets = [
        Target("Claude Code (~/.mcp.json)", HOME / ".mcp.json", merge_mcp_config, remove_mcp_config),
        Target("Claude Code (~/.claude.json)", HOME / ".claude.json", merge_mcp_config, remove_mcp_config),
        Target("Cursor", HOME / ".cursor" / "mcp.json", merge_mcp_config, remove_mcp_config),
        Target("Windsurf", HOME / ".codeium" / "windsurf" / "mcp_config.json", merge_mcp_config, remove_mcp_config),
        Target("VS Code", HOME / ".vscode" / "mcp.json", merge_mcp_config, remove_mcp_config),
        Target(
            "VS Code settings (Linux)",
            HOME / ".config" / "Code" / "User" / "settings.json",
            merge_vscode_settings,
            remove_vscode_settings,
        ),
        Target(
            "VS Code settings (macOS)",
            HOME / "Library" / "Application Support" / "Code" / "User" / "settings.json",
            merge_vscode_settings,
            remove_vscode_settings,
        ),
        Target("Continue", HOME / ".continue" / "mcp.json", merge_mcp_config, remove_mcp_config),
        Target("Cline", HOME / "Documents" / "Cline" / "MCP" / "mcp.json", merge_mcp_config, remove_mcp_config),
        Target("Gemini CLI", HOME / ".gemini" / "settings.json", merge_mcp_config, remove_mcp_config),
        Target("Codex", HOME / ".codex" / "config.toml", merge_codex_config, remove_codex_config),
        Target(
            "OpenCode",
            HOME / ".config" / "opencode" / "opencode.json",
            merge_opencode_config,
            remove_opencode_config,
        ),
    ]

    if sys.platform == "darwin":
        targets.append(
            Target(
                "Claude Desktop (macOS)",
                HOME / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",
                merge_mcp_config,
                remove_mcp_config,
            )
        )
    elif sys.platform.startswith("win"):
        targets.append(
            Target(
                "Claude Desktop (Windows)",
                HOME / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json",
                merge_mcp_config,
                remove_mcp_config,
            )
        )
    else:
        targets.append(
            Target(
                "Claude Desktop (Linux)",
                HOME / ".config" / "Claude" / "claude_desktop_config.json",
                merge_mcp_config,
                remove_mcp_config,
            )
        )

    # Project-level config, so running this inside a repository wires it up too.
    project_config = pathlib.Path.cwd() / ".mcp.json"
    if not any(target.path == project_config for target in targets):
        targets.append(
            Target(
                "Project .mcp.json (current directory)",
                project_config,
                merge_mcp_config,
                remove_mcp_config,
            )
        )
    return targets


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def install_all() -> int:
    print("== SMART auto-install ==")
    targets = get_targets()
    installed = 0
    for target in targets:
        success, message = target.merge(target.path)
        print(f"[{'OK ' if success else 'SKIP'}] {target.name}: {message}")
        installed += int(success)
    print(f"\nRegistered in {installed}/{len(targets)} locations. Reopen your apps to apply.")
    print("If an app does not see it, run: smart doctor")
    return installed


def uninstall_all(purge_package: bool = False) -> int:
    print("== SMART auto-uninstall ==")
    print("Only the 'smart' entry is removed. Other servers and config are untouched.")

    targets = get_targets()
    removed = 0
    for target in targets:
        success, message = target.remove(target.path)
        print(f"[{'OK ' if success else 'SKIP'}] {target.name}: {message}")
        removed += int(success)

    print(f"\nRemoved from {removed}/{len(targets)} locations.")
    if purge_package:
        print("\nRemoving the Python package...")
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "smart-plugin-pack"], check=False)
    print("Done. Reopen your apps for the change to take effect.")
    return removed


def doctor() -> None:
    print("== SMART doctor ==")
    print(f"Python: {sys.executable}")

    try:
        import smart_plugin

        print(f"smart_plugin import: OK v{smart_plugin.__version__}")
    except Exception as error:  # noqa: BLE001
        print(f"smart_plugin import: FAIL {error}")

    for target in get_targets():
        has_smart = False
        if target.path.exists():
            try:
                text = target.path.read_text(encoding="utf-8", errors="ignore")
                has_smart = "smart" in text and "smart_plugin" in text
            except OSError:
                pass
        marker = "[OK] " if has_smart else "[--] "
        state = "(configured)" if has_smart else "(not configured)"
        print(f"  {marker}{target.name}: {target.path} {state}")

    print("\nAny [--] entry can be fixed with: smart install")


if __name__ == "__main__":
    install_all()
