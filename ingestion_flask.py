"""Flask-based ingestion service - fast event receiver."""
from flask import Flask, request, jsonify
import os
import json
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import simple_queue
from datetime import datetime

app = Flask(__name__)

USE_REDIS = os.getenv("USE_REDIS", "false").lower() == "true"
QUEUE_NAME = "events"

if USE_REDIS:
    import redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_client = redis.Redis.from_url(REDIS_URL)
    print("Using Redis queue")
else:
    print("Using file-based queue (no Redis)")


@app.route("/event", methods=["POST"])
def post_event():
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get("site_id") or not data.get("event_type"):
            return jsonify({"error": "site_id and event_type are required"}), 400
        
        # Validate timestamp
        try:
            datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
        except:
            return jsonify({"error": "Invalid timestamp format"}), 400
        
        # Push to queue
        if USE_REDIS:
            redis_client.lpush(QUEUE_NAME, json.dumps(data, default=str))
        else:
            simple_queue.push(QUEUE_NAME, json.dumps(data, default=str))
        
        return jsonify({"status": "accepted"}), 200
    except Exception as e:
        return jsonify({"error": "failed to enqueue event"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
