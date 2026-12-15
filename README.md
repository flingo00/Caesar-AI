# Caesar AI

Hybrid local/cloud AI assistant for Android + Termux, designed around OpenAI-compatible APIs and llama.cpp.

> **Reconstructed baseline:** this is a clean foundation rebuilt from the project notes available in the conversation. It is not a byte-for-byte recovery of the original application. The graphical UI and several advanced agent features remain on the roadmap.

## Features
- Local llama.cpp server support (default: `http://127.0.0.1:8080/v1`).
- Cloud OpenAI-compatible chat-completions provider.
- `auto`, `local`, and `cloud` routing modes.
- JSON-backed conversation history.
- CLI interface for Termux.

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

## Roadmap
Mobile UI, SQLite memory, streaming, model health checks, permission-gated tools, file/project analysis, and GitHub workflows.

## Security
Never commit API keys, tokens, personal data, or model weights. Keep secrets in `.env` (ignored by Git). This baseline never executes model-generated shell commands.
