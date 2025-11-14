"""Quick system test - posts events and retrieves stats."""
import requests
import json
import time
from datetime import datetime

INGESTION_URL = "http://localhost:8000"
REPORTING_URL = "http://localhost:8001"

def test_ingestion():
    """Post several test events."""
    events = [
        {
            "site_id": "site-abc-123",
            "event_type": "page_view",
            "path": "/pricing",
            "user_id": "user-xyz-789",
            "timestamp": "2025-11-12T19:30:01Z"
        },
        {
            "site_id": "site-abc-123",
            "event_type": "page_view",
            "path": "/pricing",
            "user_id": "user-abc-111",
            "timestamp": "2025-11-12T19:31:00Z"
        },
        {
            "site_id": "site-abc-123",
            "event_type": "page_view",
            "path": "/blog/post-1",
            "user_id": "user-xyz-789",
            "timestamp": "2025-11-12T19:32:00Z"
        },
        {
            "site_id": "site-abc-123",
            "event_type": "page_view",
            "path": "/",
            "user_id": "user-def-222",
            "timestamp": "2025-11-12T19:33:00Z"
        },
    ]
    
    print("Posting events to ingestion API...")
    for event in events:
        resp = requests.post(f"{INGESTION_URL}/event", json=event)
        print(f"  {event['path']}: {resp.status_code} - {resp.json()}")
    
    print("\nWaiting 3 seconds for processor to write events to DB...")
    time.sleep(3)

def test_reporting():
    """Query stats from reporting API."""
    print("\nQuerying stats from reporting API...")
    resp = requests.get(f"{REPORTING_URL}/stats", params={
        "site_id": "site-abc-123",
        "date_str": "2025-11-12"
    })
    print(f"Status: {resp.status_code}")
    print(json.dumps(resp.json(), indent=2))

if __name__ == "__main__":
    try:
        test_ingestion()
        test_reporting()
        print("\n✅ System test complete!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
