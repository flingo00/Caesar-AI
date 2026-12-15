from dataclasses import dataclass
from pathlib import Path
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

@dataclass(frozen=True)
class Config:
    mode: str = os.getenv("CAESAR_MODE", "auto").lower()
    local_base_url: str = os.getenv("CAESAR_LOCAL_BASE_URL", "http://127.0.0.1:8080/v1").rstrip("/")
    local_model: str = os.getenv("CAESAR_LOCAL_MODEL", "local-model")
    cloud_base_url: str = os.getenv("CAESAR_CLOUD_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    cloud_model: str = os.getenv("CAESAR_CLOUD_MODEL", "gpt-4o-mini")
    cloud_api_key: str = os.getenv("CAESAR_CLOUD_API_KEY", "")
    history_path: Path = Path(os.path.expanduser(os.getenv("CAESAR_HISTORY_PATH", "~/.caesar/history.json")))
    timeout: int = int(os.getenv("CAESAR_REQUEST_TIMEOUT", "90"))

    def validate(self):
        if self.mode not in {"auto", "local", "cloud"}:
            raise ValueError("CAESAR_MODE must be auto, local, or cloud")
        if self.timeout < 1:
            raise ValueError("CAESAR_REQUEST_TIMEOUT must be positive")
        if self.mode == "cloud" and not self.cloud_api_key:
            raise ValueError("CAESAR_CLOUD_API_KEY is required in cloud mode")
