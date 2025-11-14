"""Ingestion service: receives events and pushes them to queue quickly."""
from fastapi import FastAPI, HTTPException
from models import EventIn
import os
import json
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import queue

app = FastAPI(title="Ingestion API")

USE_REDIS = os.getenv("USE_REDIS", "false").lower() == "true"
QUEUE_NAME = "events"

if USE_REDIS:
    import redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_client = redis.Redis.from_url(REDIS_URL)
    print("Using Redis queue")
else:
    print("Using file-based queue (no Redis)")


@app.post("/event")
async def post_event(event: EventIn):
    # Basic validation already performed by Pydantic
    payload = event.dict()
    # push to queue (LPUSH) so worker can BRPOP
    try:
        if USE_REDIS:
            redis_client.lpush(QUEUE_NAME, json.dumps(payload, default=str))
        else:
            queue.push(QUEUE_NAME, json.dumps(payload, default=str))
    except Exception as e:
        raise HTTPException(status_code=500, detail="failed to enqueue event")
    # Return fast without waiting for DB write
    return {"status": "accepted"}
