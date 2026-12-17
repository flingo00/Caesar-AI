import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from .config import Config
from .memory import Memory
from .router import Router

SYSTEM = {
    "role": "system",
    "content": "You are Caesar, a helpful and precise AI assistant. Be honest about uncertainty and never claim actions you did not perform."
}

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#101827">
<title>Caesar AI</title>
<style>
:root{color-scheme:dark;--bg:#0b1220;--panel:#111c2e;--line:#26364d;--text:#e8eef8;--muted:#93a4bb;--accent:#55d6be}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,-apple-system,sans-serif;min-height:100dvh}
.app{max-width:900px;margin:auto;min-height:100dvh;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 14px env(safe-area-inset-bottom)}
header{display:flex;align-items:center;justify-content:space-between;padding:16px 4px;border-bottom:1px solid var(--line)}
.brand{font-size:20px;font-weight:750;letter-spacing:.2px}.brand span{color:var(--accent)}.status{font-size:12px;color:var(--muted)}
#chat{flex:1;overflow:auto;padding:18px 0 28px;display:flex;flex-direction:column;gap:14px}
.msg{max-width:88%;padding:12px 15px;border:1px solid var(--line);border-radius:17px;white-space:pre-wrap;overflow-wrap:anywhere}
.user{align-self:flex-end;background:#18354a;border-color:#28536b}.assistant{align-self:flex-start;background:var(--panel)}
.welcome{margin:auto;text-align:center;color:var(--muted);max-width:420px;padding:24px}.welcome strong{display:block;color:var(--text);font-size:25px;margin-bottom:8px}
.composer{position:sticky;bottom:0;background:linear-gradient(transparent,var(--bg) 18%);padding:14px 0 calc(12px + env(safe-area-inset-bottom))}
form{display:flex;gap:9px;background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:8px}
textarea{flex:1;resize:none;max-height:150px;min-height:44px;border:0;outline:0;background:transparent;color:var(--text);font:inherit;padding:10px}
button{border:0;border-radius:13px;padding:0 17px;background:var(--accent);color:#06231f;font-weight:750;font-size:15px}
button:disabled{opacity:.45} .tools{display:flex;justify-content:space-between;padding:8px 3px;color:var(--muted);font-size:12px}
.tools button{background:transparent;color:var(--muted);padding:4px 8px;font-size:12px}
.typing{color:var(--muted);font-size:13px;padding:0 5px}
@media(min-width:650px){.app{padding-left:24px;padding-right:24px}.msg{max-width:78%}}
</style>
</head>
<body><main class="app">
<header><div class="brand">Caesar <span>AI</span></div><div class="status" id="status">Connecting…</div></header>
<section id="chat" aria-live="polite"><div class="welcome" id="welcome"><strong>How can I help?</strong>Your local and cloud AI assistant.</div></section>
<div class="composer"><form id="form"><textarea id="prompt" rows="1" placeholder="Message Caesar…" aria-label="Message Caesar"></textarea><button id="send" type="submit">Send</button></form>
<div class="tools"><span>Enter to send · Shift+Enter for new line</span><button id="clear" type="button">Clear conversation</button></div></div>
</main>
<script>
const chat=document.getElementById('chat'),form=document.getElementById('form'),input=document.getElementById('prompt'),send=document.getElementById('send'),statusEl=document.getElementById('status');
function add(text,role){document.getElementById('welcome')?.remove();const el=document.createElement('div');el.className='msg '+role;el.textContent=text;chat.appendChild(el);chat.scrollTop=chat.scrollHeight;return el}
async function check(){try{const r=await fetch('/api/health');const d=await r.json();statusEl.textContent='Online · '+d.mode+' mode'}catch{statusEl.textContent='Server unavailable'}}
form.addEventListener('submit',async e=>{e.preventDefault();const message=input.value.trim();if(!message)return;input.value='';input.style.height='44px';add(message,'user');send.disabled=true;const wait=add('Caesar is thinking…','assistant');
try{const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message})});const d=await r.json();if(!r.ok)throw new Error(d.error||'Request failed');wait.textContent=d.answer}
catch(err){wait.textContent='Error: '+err.message}finally{send.disabled=false;input.focus();chat.scrollTop=chat.scrollHeight}});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();form.requestSubmit()}});
input.addEventListener('input',()=>{input.style.height='44px';input.style.height=Math.min(input.scrollHeight,150)+'px'});
document.getElementById('clear').addEventListener('click',async()=>{if(!confirm('Clear this conversation?'))return;try{const r=await fetch('/api/clear',{method:'POST'});if(!r.ok)throw new Error('Could not clear history');chat.innerHTML='<div class="welcome" id="welcome"><strong>How can I help?</strong>Your local and cloud AI assistant.</div>'}catch(e){add(e.message,'assistant')}});
check();
</script></body></html>"""


def create_handler(config, router, memory):
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def _json(self, status, payload):
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/":
                body = PAGE.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif path == "/api/health":
                self._json(200, {"status": "ok", "mode": config.mode})
            else:
                self._json(404, {"error": "Not found"})

        def do_POST(self):
            path = urlparse(self.path).path
            if path not in {"/api/chat", "/api/clear"}:
                self._json(404, {"error": "Not found"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._json(400, {"error": "Invalid content length"})
                return
            if length < 0 or length > 65536:
                self._json(413, {"error": "Request too large"})
                return
            try:
                payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._json(400, {"error": "Invalid JSON"})
                return

            if path == "/api/clear":
                with lock:
                    memory.sessions["default"] = []
                    memory.save()
                self._json(200, {"status": "cleared"})
                return

            message = payload.get("message") if isinstance(payload, dict) else None
            if not isinstance(message, str) or not message.strip():
                self._json(400, {"error": "Message must be a non-empty string"})
                return
            message = message.strip()
            if len(message) > 12000:
                self._json(413, {"error": "Message is too long"})
                return
            try:
                with lock:
                    history = memory.messages("default")
                    answer = router.chat([SYSTEM] + history + [{"role": "user", "content": message}])
                    memory.append("user", message, "default")
                    memory.append("assistant", answer, "default")
                self._json(200, {"answer": answer})
            except Exception as exc:
                self._json(502, {"error": str(exc)})

        def log_message(self, fmt, *args):
            # Keep request logs concise in Termux.
            print("[Caesar Web] " + (fmt % args))

    return Handler


def main():
    config = Config()
    try:
        config.validate()
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        return 2
    host = os.getenv("CAESAR_WEB_HOST", "127.0.0.1")
    try:
        port = int(os.getenv("CAESAR_WEB_PORT", "7860"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        print("CAESAR_WEB_PORT must be between 1 and 65535")
        return 2

    memory = Memory(config.history_path)
    router = Router(config)
    server = ThreadingHTTPServer((host, port), create_handler(config, router, memory))
    print(f"Caesar AI web UI: http://{host}:{port}")
    print("Keep this Termux session running. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Caesar AI web UI.")
    finally:
        server.server_close()
    return 0
