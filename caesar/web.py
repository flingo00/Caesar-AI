import json
import os
import threading
import uuid
from dataclasses import replace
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
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#101827"><title>Caesar AI</title>
<style>
:root{color-scheme:dark;--bg:#0b1220;--panel:#111c2e;--line:#26364d;--text:#e8eef8;--muted:#93a4bb;--accent:#55d6be}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 system-ui,sans-serif;min-height:100dvh}
.app{max-width:1100px;margin:auto;min-height:100dvh;display:grid;grid-template-columns:245px 1fr;padding:env(safe-area-inset-top) 14px env(safe-area-inset-bottom)}
aside{border-right:1px solid var(--line);padding:16px 12px 16px 0;display:flex;flex-direction:column;gap:12px}
main{min-width:0;display:flex;flex-direction:column;padding-left:18px}
header{display:flex;align-items:center;justify-content:space-between;padding:15px 4px;border-bottom:1px solid var(--line);gap:10px}
.brand{font-size:20px;font-weight:800}.brand span{color:var(--accent)}.muted,.status{color:var(--muted);font-size:12px}
button,select{border:1px solid var(--line);border-radius:12px;padding:9px 12px;background:var(--panel);color:var(--text);font:inherit}
button.primary{background:var(--accent);color:#06231f;border:0;font-weight:750}
button:disabled{opacity:.45}.new{width:100%;text-align:left}
#sessions{overflow:auto;display:flex;flex-direction:column;gap:6px}
.session{width:100%;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.session.active{border-color:var(--accent);background:#183047}
#chat{flex:1;overflow:auto;padding:18px 0 28px;display:flex;flex-direction:column;gap:14px}
.msg{max-width:90%;padding:12px 15px;border:1px solid var(--line);border-radius:17px;overflow-wrap:anywhere}
.user{align-self:flex-end;background:#18354a;border-color:#28536b}.assistant{align-self:flex-start;background:var(--panel)}
.msg pre{overflow:auto;background:#080e18;padding:12px;border-radius:10px}.msg code{font-family:ui-monospace,monospace}.msg p{margin:0 0 9px}.msg p:last-child{margin-bottom:0}
.welcome{margin:auto;text-align:center;color:var(--muted);padding:24px}.welcome strong{display:block;color:var(--text);font-size:26px}
.composer{position:sticky;bottom:0;background:linear-gradient(transparent,var(--bg) 18%);padding:14px 0 calc(12px + env(safe-area-inset-bottom))}
form{display:flex;gap:9px;background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:8px}
textarea{flex:1;resize:none;max-height:160px;min-height:44px;border:0;outline:0;background:transparent;color:var(--text);font:inherit;padding:10px}
.tools{display:flex;justify-content:space-between;align-items:center;padding:8px 3px;color:var(--muted);font-size:12px}
.tools button{background:transparent;color:var(--muted);border:0;padding:4px}
.mobilebar{display:none}
@media(max-width:680px){.app{display:flex;padding-left:12px;padding-right:12px}aside{display:none}main{padding:0}.mobilebar{display:flex;gap:8px;align-items:center}#sessions.mobile-open{display:flex;position:absolute;z-index:4;top:65px;left:12px;width:min(300px,85vw);max-height:60vh;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:10px;box-shadow:0 12px 40px #0009}}
</style></head>
<body><div class="app">
<aside><div class="brand">Caesar <span>AI</span></div><button class="primary new" id="newDesk">＋ New chat</button><div class="muted">YOUR CHATS</div><div id="sessions"></div><div style="margin-top:auto" class="muted">Local-first · Private on this device</div></aside>
<main><header><div class="mobilebar"><button id="menu" aria-label="Open chats">☰</button><div class="brand">Caesar <span>AI</span></div></div><div class="status" id="status">Connecting…</div><label class="muted">Mode <select id="mode"><option value="auto">Auto</option><option value="local">Local</option><option value="cloud">Cloud</option></select></label></header>
<section id="chat" aria-live="polite"><div class="welcome" id="welcome"><strong>How can I help?</strong>Your local and cloud AI assistant.</div></section>
<div class="composer"><form id="form"><textarea id="prompt" rows="1" placeholder="Message Caesar…" aria-label="Message Caesar"></textarea><button class="primary" id="send" type="submit">Send</button></form>
<div class="tools"><span>Enter to send · Shift+Enter for new line</span><button id="clear" type="button">Clear current chat</button></div></div></main></div>
<script>
const chat=document.getElementById('chat'),form=document.getElementById('form'),input=document.getElementById('prompt'),send=document.getElementById('send'),statusEl=document.getElementById('status'),mode=document.getElementById('mode'),sessionsEl=document.getElementById('sessions');
let sessionId='default';
function escapeHTML(s){return s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function markdown(s){let safe=escapeHTML(String(s));safe=safe.replace(/```([\s\S]*?)```/g,'<pre><code>$1</code></pre>').replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>');return safe.split(/\n\n+/).map(p=>p.startsWith('<pre>')?p:'<p>'+p.replace(/\n/g,'<br>')+'</p>').join('');}
function add(text,role){document.getElementById('welcome')?.remove();const el=document.createElement('div');el.className='msg '+role;if(role==='assistant')el.innerHTML=markdown(text);else el.textContent=text;chat.appendChild(el);chat.scrollTop=chat.scrollHeight;return el}
function resetChat(){chat.innerHTML='<div class="welcome" id="welcome"><strong>How can I help?</strong>Your local and cloud AI assistant.</div>'}
async function api(url,options={}){const r=await fetch(url,options);const d=await r.json();if(!r.ok)throw new Error(d.error||'Request failed');return d}
async function loadSessions(){const d=await api('/api/sessions');sessionsEl.innerHTML='';d.sessions.forEach(s=>{const b=document.createElement('button');b.className='session'+(s.id===sessionId?' active':'');b.dataset.sessionId=s.id;b.textContent=s.title||'New chat';b.title=s.title||'New chat';b.onclick=()=>selectSession(s.id);sessionsEl.appendChild(b)})}
async function selectSession(id){sessionId=id;resetChat();const d=await api('/api/sessions/'+encodeURIComponent(id));d.messages.forEach(m=>add(m.content,m.role==='user'?'user':'assistant'));await loadSessions();sessionsEl.classList.remove('mobile-open')}
async function newChat(){const d=await api('/api/sessions',{method:'POST'});await selectSession(d.id)}
async function check(){try{const d=await api('/api/health');statusEl.textContent='Online · '+d.mode+' mode';mode.value=d.mode}catch{statusEl.textContent='Server unavailable'}}
form.addEventListener('submit',async e=>{e.preventDefault();const message=input.value.trim();if(!message)return;input.value='';input.style.height='44px';add(message,'user');send.disabled=true;const wait=add('Caesar is thinking…','assistant');try{const d=await api('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message,session_id:sessionId})});wait.innerHTML=markdown(d.answer);await loadSessions()}catch(err){wait.textContent='Error: '+err.message}finally{send.disabled=false;input.focus();chat.scrollTop=chat.scrollHeight}});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();form.requestSubmit()}});
input.addEventListener('input',()=>{input.style.height='44px';input.style.height=Math.min(input.scrollHeight,160)+'px'});
mode.addEventListener('change',async()=>{mode.disabled=true;try{const d=await api('/api/mode',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:mode.value})});statusEl.textContent='Online · '+d.mode+' mode'}catch(e){alert(e.message);check()}finally{mode.disabled=false}});
document.getElementById('newDesk').addEventListener('click',()=>newChat().catch(e=>alert(e.message)));
document.getElementById('menu').addEventListener('click',()=>sessionsEl.classList.toggle('mobile-open'));
document.getElementById('clear').addEventListener('click',async()=>{if(!confirm('Clear messages in this chat?'))return;try{await api('/api/sessions/'+encodeURIComponent(sessionId),{method:'DELETE'});await selectSession(sessionId)}catch(e){alert(e.message)}});
Promise.all([check(),loadSessions()]).then(()=>{if(!sessionsEl.children.length)newChat();else selectSession('default').catch(()=>selectSession(sessionsEl.querySelector('.session')?.dataset?.sessionId || 'default').catch(()=>newChat()))}).catch(e=>{statusEl.textContent=e.message});
</script></body></html>"""


def create_handler(config, router, memory):
    lock = threading.RLock()

    def session_summary():
        result = []
        for session_id, messages in memory.sessions.items():
            if not isinstance(messages, list):
                continue
            first = next((m.get("content", "") for m in messages if m.get("role") == "user"), "")
            result.append({"id": session_id, "title": (first[:42] + "…") if len(first) > 42 else (first or "New chat")})
        return result

    class Handler(BaseHTTPRequestHandler):
        def _json(self, status, payload):
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _body(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                raise ValueError("Invalid content length")
            if length < 0 or length > 65536:
                raise OverflowError("Request too large")
            try:
                return json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise ValueError("Invalid JSON")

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
            elif path == "/api/sessions":
                with lock:
                    self._json(200, {"sessions": session_summary()})
            elif path.startswith("/api/sessions/"):
                session_id = path.rsplit("/", 1)[-1]
                with lock:
                    if session_id not in memory.sessions:
                        self._json(404, {"error": "Session not found"})
                    else:
                        self._json(200, {"id": session_id, "messages": memory.messages(session_id)})
            else:
                self._json(404, {"error": "Not found"})

        def do_POST(self):
            nonlocal config, router
            path = urlparse(self.path).path
            if path not in {"/api/chat", "/api/sessions", "/api/mode"}:
                self._json(404, {"error": "Not found"})
                return
            try:
                payload = self._body()
            except OverflowError as exc:
                self._json(413, {"error": str(exc)})
                return
            except ValueError as exc:
                self._json(400, {"error": str(exc)})
                return

            if path == "/api/sessions":
                session_id = uuid.uuid4().hex
                with lock:
                    memory.sessions[session_id] = []
                    memory.save()
                self._json(201, {"id": session_id})
                return

            if path == "/api/mode":
                requested = payload.get("mode") if isinstance(payload, dict) else None
                if requested not in {"auto", "local", "cloud"}:
                    self._json(400, {"error": "Mode must be auto, local, or cloud"})
                    return
                try:
                    with lock:
                        candidate = replace(config, mode=requested)
                        candidate.validate()
                        config = candidate
                        router = Router(config)
                except ValueError as exc:
                    self._json(400, {"error": str(exc)})
                    return
                self._json(200, {"mode": config.mode})
                return

            message = payload.get("message") if isinstance(payload, dict) else None
            session_id = payload.get("session_id", "default") if isinstance(payload, dict) else "default"
            if not isinstance(session_id, str) or not session_id or len(session_id) > 80:
                self._json(400, {"error": "Invalid session id"})
                return
            if not isinstance(message, str) or not message.strip():
                self._json(400, {"error": "Message must be a non-empty string"})
                return
            message = message.strip()
            if len(message) > 12000:
                self._json(413, {"error": "Message is too long"})
                return
            try:
                with lock:
                    memory.sessions.setdefault(session_id, [])
                    history = memory.messages(session_id)
                    answer = router.chat([SYSTEM] + history + [{"role": "user", "content": message}])
                    memory.append("user", message, session_id)
                    memory.append("assistant", answer, session_id)
                self._json(200, {"answer": answer})
            except Exception as exc:
                self._json(502, {"error": str(exc)})

        def do_DELETE(self):
            path = urlparse(self.path).path
            if not path.startswith("/api/sessions/"):
                self._json(404, {"error": "Not found"})
                return
            session_id = path.rsplit("/", 1)[-1]
            with lock:
                if session_id not in memory.sessions:
                    self._json(404, {"error": "Session not found"})
                    return
                memory.sessions[session_id] = []
                memory.save()
            self._json(200, {"status": "cleared", "id": session_id})

        def log_message(self, fmt, *args):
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
