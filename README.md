# SMART Plugin Pack — 1 lệnh cài, dùng được ở mọi AI Agent

> **Mục tiêu:** AI làm việc nhanh + chính xác + không lặp lại. Cài 1 lần, tự nhận vào mọi AI Coding CLI và Desktop App, không cấu hình tay.

## Cài đặt — 1 lệnh

**macOS / Linux:**
```bash
curl -fsSL https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/smart-plugin-pack/main/install.sh | bash
```

**Windows (PowerShell Admin):**
```powershell
irm https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/smart-plugin-pack/main/install.ps1 | iex
```

**Hoặc bằng pip:**
```bash
pip install smart-plugin-pack
smart install
```

Sau khi cài, chạy:
```bash
smart doctor   # kiểm tra đã nhận vào những app nào
smart test     # test 5 plugin
```

## Tự nhận vào những app nào?

Install script tự quét máy và tự ghi config, không ghi đè config cũ, chỉ thêm server `smart`:

| Loại | App được hỗ trợ |
| --- | --- |
| Coding CLI | Claude Code, Cursor, Windsurf, VS Code Copilot, Continue, Cline, Roo Code, Gemini CLI, Codex, Aider, OpenCode |
| Desktop App | Claude Desktop, Cursor Desktop, VS Code, Windsurf, ChatGPT Desktop (qua MCP) |
| Local LLM | Ollama, LM Studio |
| Python | LangChain, AutoGen, CrewAI — `from smart_plugin import SmartAgent` |

## 5 Plugin

- `smart_guard` — kiểm tra prompt trước khi gọi LLM
- `smart_cache` — cache kết quả, hỏi giống nhau trả ngay
- `smart_chunk` — chia văn bản dài không đứt câu, giữ overlap
- `smart_vector` — tìm top_k cho RAG, cosine similarity
- `smart_token` — ước lượng token tiếng Việt + English chính xác

Quy trình chuẩn: `guard -> cache -> chunk -> vector -> LLM -> lưu cache`

## Dev — Đẩy lên GitHub

```bash
git init
git add .
git commit -m "feat: smart plugin pack v2.1"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/smart-plugin-pack.git
git push -u origin main
```

GitHub Actions sẽ tự: build C + ASM, chạy test Python, build wheel, tạo Release.

## Cấu trúc

```
install.sh / install.ps1      # 1 lệnh cài
src/smart_plugin/             # code Python + MCP + installer + CLI
src/c/                        # lib C + ASM nhanh (AVX2, imul, unroll 4x)
.github/workflows/ci.yml      # CI tự build + test + release
```

## Đổi GitHub username

Thay `YOUR_GITHUB_USERNAME` trong `README.md`, `install.sh`, `install.ps1`, `pyproject.toml` bằng username thật của bạn rồi push.
