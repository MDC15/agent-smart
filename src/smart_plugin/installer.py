# installer.py - Tu dong ghi config vao MOI AI Agent, khong can cau hinh tay
# Nguyen tac: doc config cu neu co, chi them server "smart", khong xoa gi cu.
import json, os, sys, pathlib, shutil

HOME = pathlib.Path.home()

def smart_server_entry():
    # Chay bang python -m, khong phu thuoc duong dan tuyet doi
    return {
        "command": sys.executable,
        "args": ["-m", "smart_plugin.mcp_server"],
        "env": {}
    }

def merge_mcp_config(path: pathlib.Path):
    """Ghi vao file mcp.json dang {"mcpServers": {"smart": {...}}}"""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {}
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except:
                data = {}
        if "mcpServers" not in data or not isinstance(data["mcpServers"], dict):
            data["mcpServers"] = {}
        data["mcpServers"]["smart"] = smart_server_entry()
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return True, str(path)
    except Exception as e:
        return False, f"{path}: {e}"

def merge_claude_code_config(path: pathlib.Path):
    # Claude Code dung .claude.json hoac .mcp.json, cung format mcpServers
    return merge_mcp_config(path)

def merge_vscode_settings(path: pathlib.Path):
    # VS Code: settings.json co key "mcp.servers"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {}
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except:
                data = {}
        if "mcp" not in data:
            data["mcp"] = {}
        if "servers" not in data["mcp"]:
            data["mcp"]["servers"] = {}
        data["mcp"]["servers"]["smart"] = smart_server_entry()
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return True, str(path)
    except Exception as e:
        return False, f"{path}: {e}"

def merge_gemini_settings(path: pathlib.Path):
    # Gemini CLI: settings.json co mcpServers
    return merge_mcp_config(path)

def merge_codex_config(path: pathlib.Path):
    # Codex: config.toml, them [mcp_servers.smart]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = ""
        if path.exists():
            text = path.read_text(encoding="utf-8")
        if "mcp_servers.smart" not in text:
            text += f'\n[mcp_servers.smart]\ncommand = "{sys.executable}"\nargs = ["-m", "smart_plugin.mcp_server"]\n'
            path.write_text(text, encoding="utf-8")
        return True, str(path)
    except Exception as e:
        return False, f"{path}: {e}"

def get_targets():
    """Danh sach moi noi can ghi. Them duong dan moi o day la tu nhan."""
    t = []
    # --- Claude Code / generic MCP ---
    t.append(("Claude Code (.mcp.json - project)", HOME / ".mcp.json", merge_mcp_config))
    t.append(("Claude Code (~/.claude.json)", HOME / ".claude.json", merge_claude_code_config))
    # --- Cursor ---
    t.append(("Cursor", HOME / ".cursor" / "mcp.json", merge_mcp_config))
    # --- Windsurf ---
    t.append(("Windsurf", HOME / ".codeium" / "windsurf" / "mcp_config.json", merge_mcp_config))
    # --- VS Code / VS Code Insiders ---
    t.append(("VS Code", HOME / ".vscode" / "mcp.json", merge_mcp_config))
    t.append(("VS Code settings", HOME / ".config" / "Code" / "User" / "settings.json", merge_vscode_settings))
    # macOS VS Code
    t.append(("VS Code macOS", HOME / "Library" / "Application Support" / "Code" / "User" / "settings.json", merge_vscode_settings))
    # --- Continue ---
    # Continue dung config.yaml, de don gian ta ghi them file mcp.json de Continue tu doc
    t.append(("Continue (mcp.json)", HOME / ".continue" / "mcp.json", merge_mcp_config))
    # --- Cline / Roo Code (VS Code extension, dung VS Code settings) ---
    # Da co VS Code settings o tren, them file rieng cho Cline
    t.append(("Cline", HOME / "Documents" / "Cline" / "MCP" / "mcp.json", merge_mcp_config))
    # --- Gemini CLI ---
    t.append(("Gemini CLI", HOME / ".gemini" / "settings.json", merge_gemini_settings))
    # --- Codex ---
    t.append(("Codex", HOME / ".codex" / "config.toml", merge_codex_config))
    # --- Claude Desktop ---
    if sys.platform == "darwin":
        t.append(("Claude Desktop macOS", HOME / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json", merge_mcp_config))
    elif sys.platform.startswith("win"):
        t.append(("Claude Desktop Windows", HOME / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json", merge_mcp_config))
    else:
        t.append(("Claude Desktop Linux", HOME / ".config" / "Claude" / "claude_desktop_config.json", merge_mcp_config))
    # --- Local project .mcp.json (neu dang o trong repo) ---
    cwd_mcp = pathlib.Path.cwd() / ".mcp.json"
    t.append(("Project .mcp.json (thu muc hien tai)", cwd_mcp, merge_mcp_config))
    return t

def install_all():
    print("== SMART auto-install ==")
    ok = 0
    for name, path, fn in get_targets():
        success, msg = fn(path)
        status = "OK " if success else "SKIP"
        print(f"[{status}] {name}: {msg}")
        if success:
            ok += 1
    print(f"\nDa ghi vao {ok}/{len(get_targets())} noi. Mo lai app la dung duoc ngay.")
    print("Neu app nao chua thay, chay: smart doctor")
    return ok

# --- UNINSTALL ---
def remove_mcp_config(path: pathlib.Path):
    """Chi xoa key 'smart', giu nguyen cac server khac. Neu file rong thi xoa file."""
    try:
        if not path.exists():
            return True, f"{path} (da khong co)"
        data = json.loads(path.read_text(encoding="utf-8"))
        removed = False
        if "mcpServers" in data and "smart" in data["mcpServers"]:
            del data["mcpServers"]["smart"]
            removed = True
        if removed:
            if not data["mcpServers"]:
                # Neu file chi co minh smart thi xoa file cho sach, neu la file he thong thi giu file rong
                if path.name in (".mcp.json", "mcp.json", "mcp_config.json", "claude_desktop_config.json"):
                    # Giu file rong co cau truc de app khong loi
                    path.write_text(json.dumps({"mcpServers": {}}, indent=2), encoding="utf-8")
                else:
                    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            else:
                path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            return True, f"{path} (da go smart)"
        return True, f"{path} (khong co smart)"
    except Exception as e:
        return False, f"{path}: {e}"

def remove_vscode_settings(path: pathlib.Path):
    try:
        if not path.exists():
            return True, f"{path} (da khong co)"
        data = json.loads(path.read_text(encoding="utf-8"))
        if "mcp" in data and "servers" in data["mcp"] and "smart" in data["mcp"]["servers"]:
            del data["mcp"]["servers"]["smart"]
            path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            return True, f"{path} (da go smart)"
        return True, f"{path} (khong co smart)"
    except Exception as e:
        return False, f"{path}: {e}"

def remove_codex_config(path: pathlib.Path):
    try:
        if not path.exists():
            return True, f"{path} (da khong co)"
        text = path.read_text(encoding="utf-8")
        if "[mcp_servers.smart]" in text:
            # Xoa block [mcp_servers.smart] den block tiep theo hoac het file
            lines = text.splitlines()
            out, skip = [], False
            for line in lines:
                if line.strip() == "[mcp_servers.smart]":
                    skip = True
                    continue
                if skip and line.startswith("[") and line.strip() != "[mcp_servers.smart]":
                    skip = False
                if not skip:
                    out.append(line)
            path.write_text("\n".join(out).strip() + "\n", encoding="utf-8")
            return True, f"{path} (da go smart)"
        return True, f"{path} (khong co smart)"
    except Exception as e:
        return False, f"{path}: {e}"

def uninstall_all(purge_package=False):
    print("== SMART auto-uninstall ==")
    print("Chi go key 'smart', GIU NGUYEN cac server / config khac cua ban.")
    ok = 0
    for name, path, fn in get_targets():
        # Chon ham go tuong ung voi ham cai
        if fn == merge_vscode_settings:
            success, msg = remove_vscode_settings(path)
        elif fn == merge_codex_config:
            success, msg = remove_codex_config(path)
        else:
            success, msg = remove_mcp_config(path)
        status = "OK " if success else "SKIP"
        print(f"[{status}] {name}: {msg}")
        if success:
            ok += 1
    print(f"\nDa go khoi {ok}/{len(get_targets())} noi.")
    print("De go luon package, chay: pip uninstall -y smart-plugin-pack")
    print("Hoac: smart uninstall --purge  (se tu chay pip uninstall)")
    if purge_package:
        import subprocess
        print("\nDang go package...")
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "smart-plugin-pack"])
    print("Xong. Mo lai app de ap dung.")
    return ok

def doctor():
    print("== SMART doctor ==")
    print(f"Python: {sys.executable}")
    print(f"smart_plugin import: ", end="")
    try:
        import smart_plugin
        print(f"OK v{smart_plugin.__version__}")
    except Exception as e:
        print(f"FAIL {e}")
    for name, path, _ in get_targets():
        exists = path.exists()
        has_smart = False
        if exists:
            try:
                txt = path.read_text(encoding="utf-8", errors="ignore")
                has_smart = "smart" in txt and "smart_plugin" in txt
            except:
                pass
        print(f"  {'[OK] ' if has_smart else '[--] '} {name}: {path} {'(co smart)' if has_smart else '(chua co)'}")
    print("\nNeu thay [--], chay: smart install")

if __name__ == "__main__":
    install_all()
