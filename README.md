# SMART Plugin Pack

[![CI/CD](https://github.com/MDC15/agent-smart/actions/workflows/ci.yml/badge.svg)](https://github.com/MDC15/agent-smart/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A dependency-free toolkit that makes AI agents faster, more accurate and less
repetitive. Install once and the `smart` MCP server is registered automatically
in the AI coding tools you already use.

## Features

- **Five focused plugins** for prompt guarding, caching, chunking, vector
  search and token estimation.
- **One-command installation** on macOS, Linux and Windows.
- **Automatic MCP registration** for popular CLI and desktop clients.
- **Safe configuration changes** — only the `smart` entry is added or removed.
- **Zero runtime dependencies**; optional native C/AVX2 acceleration included.
- **CI/CD included** for testing, native builds and tagged releases.

## Requirements

- Python 3.9 or newer, including the `venv` module
- PowerShell on Windows
- Optional: `gcc`, `nasm` and an x86-64 CPU with AVX2 for the native library

## Installation

The one-command installers create a private virtual environment, so they work
on PEP 668 "externally managed" Pythons (Homebrew, Debian, Ubuntu, ...) without
changing the system interpreter.

### macOS / Linux

```bash
curl -fsSL https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/install.sh | bash
```

This installs the package into `~/.local/share/smart-plugin-pack/venv` and
creates the `smart` and `smart-mcp` wrappers in `~/.local/bin`. If that folder
is not on your `PATH`, add it and reopen your shell:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/install.ps1 | iex
```

Windows uses `%LOCALAPPDATA%\smart-plugin-pack\venv` and writes `smart.cmd` /
`smart-mcp.cmd` to `%USERPROFILE%\.local\bin`. Add that folder to your user
`PATH` if it is missing.

### With an existing Python environment

If you already manage a virtual environment, install the package into it
instead:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install git+https://github.com/MDC15/agent-smart.git
smart install
```

Verify the installation:

```bash
smart --version
smart doctor   # show which clients are configured
smart test     # exercise all five plugins
```

### Installing from a fork

The scripts target `MDC15/agent-smart` by default. Point them at another
repository with `SMART_REPO`:

```bash
SMART_REPO=your-user/your-repo curl -fsSL \
  https://raw.githubusercontent.com/your-user/your-repo/main/scripts/install.sh | bash
```

### Installer environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `SMART_REPO` | `MDC15/agent-smart` | GitHub repository to install from |
| `SMART_HOME` | `~/.local/share/smart-plugin-pack` | Virtual environment and data directory |
| `SMART_BIN_DIR` | `~/.local/bin` | Where `smart` and `smart-mcp` wrappers are written |
| `SMART_PACKAGE_SPEC` | unset | Custom pip requirement (local path, wheel, URL) for offline or CI installs |

## Supported clients

The installer adds the `smart` MCP server to the configuration files it finds.
Existing servers and settings are preserved. If a JSON/JSONC file cannot be
parsed, the file is left untouched and the installer reports a warning.

| Category | Clients |
| --- | --- |
| Coding CLI / IDE | Claude Code, Cursor, Windsurf, VS Code, Continue, Cline, Gemini CLI, Codex, OpenCode |
| Desktop apps | Claude Desktop (macOS, Windows, Linux), Cursor Desktop, VS Code, Windsurf |
| Python | Any project that imports `SmartAgent` directly |

Run `smart doctor` to see the exact paths checked on your machine.

## Plugins

| Plugin | Purpose |
| --- | --- |
| `smart_guard` | Validate and trim prompts before calling an LLM |
| `smart_cache` | Cache answers and serve repeated prompts instantly |
| `smart_chunk` | Split long text on sentence boundaries with overlap |
| `smart_vector` | Rank documents by cosine similarity for RAG |
| `smart_token` | Estimate tokens for Vietnamese and English text |

Recommended pipeline:

```text
guard -> cache -> chunk -> vector -> LLM -> save cache
```

## Usage

### Python library

```python
from smart_plugin import SmartAgent

agent = SmartAgent()

print(agent.call("smart_token", {"text": "Đây là tiếng Việt có dấu"}))
print(
    agent.call(
        "smart_chunk",
        {"text": "Câu một. Câu hai. " * 100, "chunk_size": 500},
    )
)
```

### MCP server

```bash
smart mcp
# or
python -m smart_plugin.mcp_server
```

### Command line

```text
smart install     Register the MCP server in supported clients
smart uninstall   Remove only the smart entry
smart doctor      Show which clients are configured
smart test        Run the five built-in plugins
smart mcp         Start the MCP server over stdio
smart --version   Print the installed version
```

## Uninstallation

```bash
# Remove the smart entry and keep every other server/config
curl -fsSL https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/uninstall.sh | bash

# Also remove the package, virtual environment and wrappers
curl -fsSL https://raw.githubusercontent.com/MDC15/agent-smart/main/scripts/uninstall.sh | bash -s -- --purge
```

On Windows, run `scripts/uninstall.ps1`. Set `$env:SMART_PURGE = "1"` first if
you also want to remove the package.

## Development

```bash
git clone https://github.com/MDC15/agent-smart.git
cd agent-smart
python -m pip install -e ".[dev]"
python -m pytest
```

Run the installer from the repository:

```bash
bash scripts/install.sh        # macOS / Linux
pwsh scripts/install.ps1       # Windows
```

Build the optional native library:

```bash
cd src/c
nasm -f elf64 smart_asm.asm -o smart_asm.o
gcc -O2 -Wall -Wextra -fPIC -DSMART_USE_ASM -c smart.c -o smart.o
ar rcs libsmart.a smart.o smart_asm.o
```

## CI/CD

The workflow in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs
automatically.

| Event | What happens |
| --- | --- |
| Push to `main` or any pull request | Tests the minimum Python (3.9) on Ubuntu 22.04 and Python 3.12 on Ubuntu, macOS and Windows; runs unit and self-tests; runs an install/uninstall smoke test; validates shell/PowerShell scripts; builds the C/AVX2 library and runs a native smoke test |
| Push a `v*` tag | Builds `sdist` and `wheel` and creates a GitHub Release |

Publish a release:

```bash
git tag v2.1.0
git push origin v2.1.0
```

## Project structure

```text
.github/workflows/ci.yml   CI/CD pipeline
scripts/install.sh         One-command install for macOS/Linux
scripts/install.ps1        One-command install for Windows
scripts/uninstall.sh       Uninstall for macOS/Linux
scripts/uninstall.ps1      Uninstall for Windows
src/smart_plugin/          Python package, CLI, MCP server and installer
src/c/                     Optional C and AVX2 assembly library
tests/                     pytest suite and native smoke test
```

## License

Released under the [MIT License](LICENSE).
