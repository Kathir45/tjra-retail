"""Processor worker: pulls events from queue and writes them to the DB."""
import os
import json
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from db import engine, events, init_db
from sqlalchemy import insert
from datetime import datetime
import simple_queue

USE_REDIS = os.getenv("USE_REDIS", "false").lower() == "true"
QUEUE_NAME = "events"

if USE_REDIS:
    import redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    r = redis.Redis.from_url(REDIS_URL)
    print("Processor using Redis queue")
else:
    print("Processor using file-based queue")


def process_loop():
    # Ensure DB exists
    init_db()
    conn = engine.connect()
    try:
        while True:
            # BRPOP returns (queue, data) or None
            if USE_REDIS:
                item = r.brpop(QUEUE_NAME, timeout=5)
            else:
                item = simple_queue.pop(QUEUE_NAME, timeout=5)
            
            if not item:
                continue
            _, raw = item
            try:
                payload = json.loads(raw)
                # ensure timestamp parsed
                ts = payload.get("timestamp")
                if isinstance(ts, str):
                    ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                ins = insert(events).values(
                    site_id=payload.get("site_id"),
                    event_type=payload.get("event_type"),
                    path=payload.get("path"),
                    user_id=payload.get("user_id"),
                    timestamp=ts,
                )
                conn.execute(ins)
                conn.commit()
                print(f"Processed event: {payload.get('site_id')} - {payload.get('path')}")
            except Exception as e:
                print("Failed to process item:", e)
                # In production, you'd push to a dead-letter queue
    finally:
        conn.close()


if __name__ == "__main__":
    print("Starting processor...")
    process_loop()
