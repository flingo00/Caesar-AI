import json
from pathlib import Path

class Memory:
    def __init__(self, path):
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.sessions = self._load()

    def _load(self):
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}

    def messages(self, session_id="default"):
        return list(self.sessions.get(session_id, []))

    def append(self, role, content, session_id="default"):
        self.sessions.setdefault(session_id, []).append({"role": role, "content": content})
        self.save()

    def save(self):
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(self.sessions, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)
