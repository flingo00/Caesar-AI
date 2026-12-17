# Caesar AI

Hybrid local/cloud AI assistant for Android + Termux, designed around OpenAI-compatible APIs and llama.cpp.

> **Reconstructed baseline:** this is a clean foundation rebuilt from the project notes available in the conversation. It is not a byte-for-byte recovery of the original application. The graphical UI and several advanced agent features remain on the roadmap.

## Features
- Local llama.cpp server support (default: `http://127.0.0.1:8080/v1`).
- Cloud OpenAI-compatible chat-completions provider.
- `auto`, `local`, and `cloud` routing modes.
- JSON-backed conversation history with separate chat sessions.
- CLI interface for Termux.
- Mobile-friendly local web UI with Markdown-style message rendering.
- Runtime Auto / Local / Cloud mode selector in the web UI.

## Install
```bash
pkg update && pkg upgrade
pkg install python git
git clone https://github.com/flingo00/Caesar-AI.git
cd Caesar-AI
python -m pip install -r requirements.txt
cp .env.example .env
python -m caesar
```

Run llama.cpp separately, for example:
```bash
./llama-server -m ~/AI/models/Qwen2.5-1.5B-Q4.gguf --host 127.0.0.1 --port 8080 -c 2048
```

See [Termux setup](docs/TERMUX.md), [configuration](docs/CONFIGURATION.md), and [architecture](docs/ARCHITECTURE.md).

## Mobile web UI

Start the local mobile interface from Termux:
```bash
python -m caesar --web
```

Then open `http://127.0.0.1:7860` in the Android browser. Keep the Termux process running while using the interface. The server binds to localhost by default, so it is intended for use on the same device.

Optional settings:
- `CAESAR_WEB_HOST` (default: `127.0.0.1`)
- `CAESAR_WEB_PORT` (default: `7860`)

The interface supports multiple chat sessions, clearing the current session, and switching Auto / Local / Cloud at runtime. Cloud mode requires a configured `CAESAR_CLOUD_API_KEY`. Changes to the selected mode apply until the server restarts.

For safety, do not expose the web server to a public network without adding authentication and transport security.

## Roadmap
SQLite memory, streaming responses, model health checks, permission-gated tools, file/project analysis, and GitHub workflows. The current web UI is a local browser interface, not a native Android APK.

## Security
Never commit API keys, tokens, personal data, or model weights. Keep secrets in `.env` (ignored by Git). This baseline never executes model-generated shell commands.
