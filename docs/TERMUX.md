# Termux setup

1. Install Termux from its official distribution.
2. Run `pkg update && pkg upgrade`.
3. Install Python and Git: `pkg install python git`.
4. Clone this repository and install requirements.
5. Start llama.cpp's `llama-server` separately when using a local GGUF model.
6. Keep the server bound to `127.0.0.1` unless you understand the network exposure.

Suggested paths from the project notes:
- `~/AI/agent/caesar.py`
- `~/AI/llama.cpp`
- `~/AI/models/Qwen2.5-1.5B-Q4.gguf`

A previously tested configuration used port 8080, context 2048, four slots, and eight threads. Actual performance depends on model, build, and device thermals.
