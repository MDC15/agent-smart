# cli.py - smart install / uninstall / doctor / test / mcp
import sys, argparse

def main():
    p = argparse.ArgumentParser(prog="smart", description="SMART Plugin Pack")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("install", help="Tu ghi config vao moi AI Agent")
    uninstall_p = sub.add_parser("uninstall", help="Go SMART khoi moi AI Agent, giu nguyen config khac")
    uninstall_p.add_argument("--purge", action="store_true", help="Go luon package bang pip")
    sub.add_parser("doctor", help="Kiem tra da nhan vao app nao")
    sub.add_parser("test", help="Test 5 plugin")
    sub.add_parser("mcp", help="Chay MCP server (stdio)")
    args = p.parse_args()
    if args.cmd == "install" or args.cmd is None:
        from .installer import install_all
        install_all()
    elif args.cmd == "uninstall":
        from .installer import uninstall_all
        uninstall_all(purge_package=getattr(args, "purge", False))
    elif args.cmd == "doctor":
        from .installer import doctor
        doctor()
    elif args.cmd == "test":
        from .agent import SmartAgent
        a = SmartAgent()
        print("list_tools:")
        print(a.list_tools())
        print("\nTest smart_token (tieng Viet):", a.call("smart_token", {"text": "Đây là đoạn văn tiếng Việt có dấu"}))
        print("Test smart_chunk:", a.call("smart_chunk", {"text": "Câu một. Câu hai. " * 50, "chunk_size": 500})["count"], "chunks")
        print("Test smart_guard:", a.call("smart_guard", {"prompt": "Hello", "max_tokens": 4000}))
        print("Test smart_cache:", a.call("smart_cache", {"prompt": "Hello"}))
        print("Test smart_vector:", a.call("smart_vector", {"query_vec": [1,0], "docs_vec": [[1,0],[0,1]], "top_k": 1}))
        print("\nOK - 5 plugin chay duoc")
    elif args.cmd == "mcp":
        from .mcp_server import run_stdio
        run_stdio()
    else:
        p.print_help()

if __name__ == "__main__":
    main()
