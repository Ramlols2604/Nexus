import hashlib
from pathlib import Path

CACHE_DIR = Path(__file__).resolve().parents[3] / "data" / "raw"


def _path(url, cache_dir):
    return Path(cache_dir) / hashlib.sha256(url.encode()).hexdigest()


def read(url, cache_dir=CACHE_DIR):
    path = _path(url, cache_dir)
    if path.exists():
        return path.read_text(encoding="utf-8")
    return None


def write(url, text, cache_dir=CACHE_DIR):
    path = _path(url, cache_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
