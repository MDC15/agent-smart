# mcp_server.py - MCP server chuan, chay bang stdio
import sys, json
from .agent import SmartAgent

agent = SmartAgent()

TOOLS = [
    {"name": "smart_chunk", "description": "Chia van ban dai thanh chunk khong dut cau", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "chunk_size": {"type": "integer"}}, "required": ["text"]}},
    {"name": "smart_token", "description": "Uoc luong token tieng Viet + English", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "smart_cache", "description": "Kiem tra cache truoc khi goi LLM", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string"}}, "required": ["prompt"]}},
    {"name": "smart_vector", "description": "Tim top_k doan van lien quan nhat", "inputSchema": {"type": "object", "properties": {"query_vec": {"type": "array"}, "docs_vec": {"type": "array"}, "top_k": {"type": "integer"}}, "required": ["query_vec", "docs_vec"]}},
    {"name": "smart_guard", "description": "Kiem tra prompt truoc khi goi LLM", "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string"}, "max_tokens": {"type": "integer"}}, "required": ["prompt"]}},
]

def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()

def run_stdio():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except:
            continue
        method = req.get("method")
        rid = req.get("id", 0)
        if method == "initialize":
            send({"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "smart", "version": "2.1.0"}}})
        elif method == "tools/list":
            send({"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            name = req["params"]["name"]
            args = req["params"].get("arguments", {})
            try:
                result = agent.call(name, args)
                send({"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}})
            except Exception as e:
                send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32603, "message": str(e)}})

if __name__ == "__main__":
    run_stdio()
