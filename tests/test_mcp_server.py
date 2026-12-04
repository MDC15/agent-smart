import json

import pytest

from smart_plugin import __version__
from smart_plugin.mcp_server import TOOLS, handle_request


def call(method, params=None, request_id=1):
    request = {"jsonrpc": "2.0", "method": method, "id": request_id}
    if params is not None:
        request["params"] = params
    return handle_request(request)


def test_initialize_reports_server_info():
    response = call("initialize")

    assert response["result"]["serverInfo"] == {"name": "smart", "version": __version__}
    assert "tools" in response["result"]["capabilities"]


def test_tools_list_exposes_five_tools():
    response = call("tools/list")

    assert response["result"]["tools"] == TOOLS
    assert len(TOOLS) == 5


def test_tools_call_returns_text_content():
    response = call("tools/call", {"name": "smart_token", "arguments": {"text": "xin chào"}})

    payload = json.loads(response["result"]["content"][0]["text"])
    assert payload["is_vietnamese"] is True


def test_unknown_tool_returns_jsonrpc_error():
    response = call("tools/call", {"name": "nope", "arguments": {}})

    assert response["error"]["code"] == -32603


def test_unknown_method_returns_error():
    response = call("unknown/method")

    assert response["error"]["code"] == -32601


def test_notification_is_not_answered():
    assert handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None


def test_ping_is_answered():
    assert call("ping") == {"jsonrpc": "2.0", "id": 1, "result": {}}


@pytest.mark.parametrize("tool", TOOLS)
def test_tool_schema_is_valid(tool):
    assert tool["inputSchema"]["type"] == "object"
    assert "required" in tool["inputSchema"]
