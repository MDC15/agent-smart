import json

from smart_plugin import installer


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_merge_mcp_config_preserves_existing_servers(tmp_path):
    config = tmp_path / "mcp.json"
    config.write_text(json.dumps({"mcpServers": {"other": {"command": "other"}}}), encoding="utf-8")

    success, _ = installer.merge_mcp_config(config)
    data = read(config)

    assert success is True
    assert data["mcpServers"]["other"] == {"command": "other"}
    assert data["mcpServers"]["smart"]["args"] == ["-m", "smart_plugin.mcp_server"]


def test_remove_mcp_config_keeps_other_servers(tmp_path):
    config = tmp_path / "mcp.json"
    config.write_text(
        json.dumps({"mcpServers": {"smart": {"command": "x"}, "other": {"command": "y"}}}),
        encoding="utf-8",
    )

    success, _ = installer.remove_mcp_config(config)
    data = read(config)

    assert success is True
    assert "smart" not in data["mcpServers"]
    assert data["mcpServers"]["other"] == {"command": "y"}


def test_merge_mcp_config_refuses_to_overwrite_invalid_json(tmp_path):
    config = tmp_path / "mcp.json"
    original = "{ this is not valid json"
    config.write_text(original, encoding="utf-8")

    success, message = installer.merge_mcp_config(config)

    assert success is False
    assert "invalid" in message.lower() or "expect" in message.lower()
    assert config.read_text(encoding="utf-8") == original


def test_jsonc_comments_and_trailing_commas_are_preserved_as_data(tmp_path):
    config = tmp_path / "settings.json"
    config.write_text(
        """
        {
          // user setting
          "editor.fontSize": 14,
          "mcp": {
            "servers": {
              "other": {"command": "other"},
            },
          },
        }
        """,
        encoding="utf-8",
    )

    success, _ = installer.merge_vscode_settings(config)
    data = read(config)

    assert success is True
    assert data["editor.fontSize"] == 14
    assert data["mcp"]["servers"]["other"] == {"command": "other"}
    assert "smart" in data["mcp"]["servers"]


def test_vscode_remove_keeps_other_servers(tmp_path):
    config = tmp_path / "settings.json"
    config.write_text(
        json.dumps({"mcp": {"servers": {"smart": {}, "other": {"command": "x"}}}}),
        encoding="utf-8",
    )

    installer.remove_vscode_settings(config)

    assert read(config)["mcp"]["servers"] == {"other": {"command": "x"}}


def test_codex_merge_and_remove(tmp_path):
    config = tmp_path / "config.toml"
    config.write_text('model = "gpt-5"\n', encoding="utf-8")

    success, _ = installer.merge_codex_config(config)
    text = config.read_text(encoding="utf-8")

    assert success is True
    assert "[mcp_servers.smart]" in text
    assert 'model = "gpt-5"' in text

    installer.merge_codex_config(config)
    assert config.read_text(encoding="utf-8").count("[mcp_servers.smart]") == 1

    installer.remove_codex_config(config)
    text = config.read_text(encoding="utf-8")
    assert "[mcp_servers.smart]" not in text
    assert 'model = "gpt-5"' in text


def test_opencode_merge_and_remove(tmp_path):
    config = tmp_path / "opencode.json"
    config.write_text(json.dumps({"theme": "dark"}), encoding="utf-8")

    installer.merge_opencode_config(config)
    data = read(config)

    assert data["theme"] == "dark"
    assert data["mcp"]["smart"]["type"] == "local"
    assert data["mcp"]["smart"]["command"][1:] == ["-m", "smart_plugin.mcp_server"]

    installer.remove_opencode_config(config)
    assert "smart" not in read(config)["mcp"]


def test_targets_have_unique_names():
    names = [target.name for target in installer.get_targets()]

    assert len(names) == len(set(names))
