"""Command line interface: smart install | uninstall | doctor | test | mcp."""

from __future__ import annotations

import argparse

from . import __version__


def _run_self_test() -> None:
    from .agent import SmartAgent

    agent = SmartAgent()
    print("Available tools:")
    print(agent.list_tools())
    print()
    print("smart_token (Vietnamese):", agent.call("smart_token", {"text": "Đây là đoạn văn tiếng Việt có dấu"}))
    print(
        "smart_chunk:",
        agent.call("smart_chunk", {"text": "Câu một. Câu hai. " * 50, "chunk_size": 500})["count"],
        "chunks",
    )
    print("smart_guard:", agent.call("smart_guard", {"prompt": "Hello", "max_tokens": 4000}))
    print("smart_cache:", agent.call("smart_cache", {"prompt": "Hello"}))
    print(
        "smart_vector:",
        agent.call("smart_vector", {"query_vec": [1, 0], "docs_vec": [[1, 0], [0, 1]], "top_k": 1}),
    )
    print("\nOK - all 5 plugins are working")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="smart", description="SMART Plugin Pack")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("install", help="Register the MCP server in every supported AI app")
    uninstall_parser = sub.add_parser(
        "uninstall", help="Remove the smart entry, keeping all other config"
    )
    uninstall_parser.add_argument(
        "--purge", action="store_true", help="Also uninstall the Python package via pip"
    )
    sub.add_parser("doctor", help="Show which apps are configured")
    sub.add_parser("test", help="Run the 5 built-in plugins")
    sub.add_parser("mcp", help="Run the MCP server over stdio")

    args = parser.parse_args(argv)

    if args.cmd in (None, "install"):
        from .installer import install_all

        install_all()
    elif args.cmd == "uninstall":
        from .installer import uninstall_all

        uninstall_all(purge_package=args.purge)
    elif args.cmd == "doctor":
        from .installer import doctor

        doctor()
    elif args.cmd == "test":
        _run_self_test()
    elif args.cmd == "mcp":
        from .mcp_server import run_stdio

        run_stdio()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
