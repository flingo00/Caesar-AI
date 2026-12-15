# Architecture

```
CLI -> Router -> Provider (local llama.cpp / cloud API)
          |             |
          +-> Memory <--+
```

- `config.py`: environment-backed settings.
- `providers.py`: OpenAI-compatible HTTP client.
- `router.py`: provider selection and fallback.
- `memory.py`: JSON session storage.
- `cli.py`: interactive terminal loop.

This baseline does not execute arbitrary tools or shell commands. The graphical UI and advanced agent capabilities are planned, not implemented.
