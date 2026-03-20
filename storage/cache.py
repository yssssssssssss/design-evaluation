import json
import hashlib
from pathlib import Path
from typing import Optional, Any

class FileCache:
    def __init__(self, cache_dir: str = ".cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _key_to_path(self, key: str) -> Path:
        hashed = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{hashed}.json"

    def get(self, key: str) -> Optional[dict]:
        path = self._key_to_path(key)
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return None

    def set(self, key: str, value: Any):
        path = self._key_to_path(key)
        path.write_text(json.dumps(value, ensure_ascii=False, default=str), encoding="utf-8")

    def clear(self):
        for f in self.cache_dir.glob("*.json"):
            f.unlink()
