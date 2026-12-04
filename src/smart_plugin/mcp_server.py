"""SMART MCP server (stdio, JSON-RPC 2.0).

Run with ``smart mcp`` or ``python -m smart_plugin.mcp_server``.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Optional

from . import __version__
from .agent import SmartAgent

agent = SmartAgent()

TOOLS = [
    {
        "name": "smart_chunk",
        "description": "Chia van ban dai thanh chunk khong dut cau",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "chunk_size": {"type": "integer"},
                "overlap": {"type": "integer"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "smart_token",
        "description": "Uoc luong token tieng Viet + English",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
    {
        "name": "smart_cache",
        "description": "Kiem tra cache truoc khi goi LLM",
        "inputSchema": {
            "type": "object",
            "properties": {"prompt": {"type": "string"}},
            "required": ["prompt"],
        },
    },
    {
        "name": "smart_vector",
        "description": "Tim top_k doan van lien quan nhat",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query_vec": {"type": "array"},
                "docs_vec": {"type": "array"},
                "top_k": {"type": "integer"},
            },
            "required": ["query_vec", "docs_vec"],
        },
    },
    {
        "name": "smart_guard",
        "description": "Kiem tra prompt truoc khi goi LLM",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "max_tokens": {"type": "integer"},
            },
            "required": ["prompt"],
        },
    },
]


def _error(request_id: Any, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def handle_request(request: dict) -> Optional[dict]:
    """Turn one JSON-RPC request into a response. Returns None for notifications."""
    method = request.get("method")
    request_id = request.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "smart", "version": __version__},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": request_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        params = request.get("params") or {}
        name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            result = agent.call(name, arguments)
        except Exception as error:  # noqa: BLE001 - report tool errors to the client
            return _error(request_id, -32603, str(error))
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]},
        }

    # Client notifications such as notifications/initialized have no id and need no reply.
    if request_id is None:
        return None

    return _error(request_id, -32601, f"Method not found: {method}")


def send(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_stdio() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            send(_error(None, -32700, "Parse error"))
            continue

        response = handle_request(request)
        if response is not None:
            send(response)


if __name__ == "__main__":
    run_stdio()
