"""Simple file-based queue fallback for environments without Redis."""
import json
import os
import time
from pathlib import Path
from threading import Lock

QUEUE_DIR = Path("./queue_data")
QUEUE_DIR.mkdir(exist_ok=True)

_lock = Lock()


def push(queue_name: str, item: str):
    """Push item to queue (LPUSH equivalent)."""
    with _lock:
        filename = QUEUE_DIR / f"{queue_name}_{int(time.time() * 1000000)}.json"
        filename.write_text(item, encoding="utf-8")


def pop(queue_name: str, timeout: int = 5):
    """Pop item from queue (BRPOP equivalent). Returns (queue_name, item) or None."""
    start = time.time()
    while time.time() - start < timeout:
        with _lock:
            files = sorted(QUEUE_DIR.glob(f"{queue_name}_*.json"))
            if files:
                oldest = files[0]
                data = oldest.read_text(encoding="utf-8")
                oldest.unlink()
                return (queue_name, data)
        time.sleep(0.1)
    return None
