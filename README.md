# Website Analytics Ingestion + Reporting

This repository implements a backend to ingest website analytics events very quickly, process them asynchronously, and provide aggregated reporting.

## Architecture

**Three Components:**

1. **Ingestion API** (`ingestion_flask.py`) — Flask service that validates incoming events and pushes them into a queue. Returns immediately after enqueueing (very fast, non-blocking).
2. **Processor Worker** (`processor/worker.py`) — Background worker that pulls events from the queue and writes them to the database (SQLite by default).
3. **Reporting API** (`reporting_flask.py`) — Flask service that reads aggregated stats from the database and returns JSON summaries.

### Why This Queueing Approach?

- **File-based queue** (with optional Redis) is used as a simple, fast queue.
- The ingestion path performs only a quick write to the queue, which is fast and non-blocking for the client.
- Heavy work (DB writes, processing) is moved to the worker, which can scale horizontally.
- **Redis** can be enabled via environment variable `USE_REDIS=true` for production deployments.

## Database Schema

**Table: `events`**
- `id` INTEGER PRIMARY KEY
- `site_id` TEXT NOT NULL (indexed)
- `event_type` TEXT NOT NULL
- `path` TEXT
- `user_id` TEXT
- `timestamp` DATETIME (stored in UTC)

## Setup Instructions

### Prerequisites
- Python 3.10+ 
- (Optional) Redis server for production use

### Installation

1. **Create virtual environment and install dependencies:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **(Optional) Start Redis:**
   ```powershell
   docker run -p 6379:6379 -d redis:7
   ```
   Then set environment variable:
   ```powershell
   $env:USE_REDIS="true"
   ```

### Running the System

Start each service in a separate terminal (or use `Start-Process` on Windows):

1. **Ingestion API (port 8000):**
   ```powershell
   python ingestion_flask.py
   ```

2. **Reporting API (port 8001):**
   ```powershell
   python reporting_flask.py
   ```

3. **Processor Worker:**
   ```powershell
   python processor\worker.py
   ```

## API Usage

### POST /event (Ingestion)

Accepts and enqueues analytics events.

**Example (PowerShell):**
```powershell
curl.exe -X POST http://localhost:8000/event -H "Content-Type: application/json" -d '{
  \"site_id\": \"site-abc-123\",
  \"event_type\": \"page_view\",
  \"path\": \"/pricing\",
  \"user_id\": \"user-xyz-789\",
  \"timestamp\": \"2025-11-12T19:30:01Z\"
}'
```

**Response:**
```json
{"status": "accepted"}
```

### GET /stats (Reporting)

Returns aggregated analytics for a given site and optional date.

**Example (PowerShell):**
```powershell
curl.exe "http://localhost:8001/stats?site_id=site-abc-123&date_str=2025-11-12"
```

**Response:**
```json
{
  "site_id": "site-abc-123",
  "date": "2025-11-12",
  "total_views": 1450,
  "unique_users": 212,
  "top_paths": [
    { "path": "/pricing", "views": 700 },
    { "path": "/blog/post-1", "views": 500 },
    { "path": "/", "views": 250 }
  ]
}
```

## Testing

Run the automated system test:
```powershell
python test_system.py
```

This will:
1. Post several test events to the ingestion API
2. Wait for the processor to write them to the database
3. Query the reporting API for aggregated stats
4. Display the results

## Production Considerations

- **Database**: Switch from SQLite to PostgreSQL via `DATABASE_URL` environment variable
- **Queue**: Enable Redis with `USE_REDIS=true` for better performance and reliability
- **Scaling**: Run multiple ingestion API instances behind a load balancer
- **Scaling**: Run multiple processor workers to handle high event volumes
- **Monitoring**: Add instrumentation, metrics (e.g., Prometheus), and logging
- **Error Handling**: Implement dead-letter queue for failed events
- **Security**: Add authentication, rate limiting, and input validation
- **WSGI Server**: Use Gunicorn or uWSGI instead of Flask's development server

## Project Structure

```
TJRA Retail/
├── ingestion_flask.py      # Ingestion API (Flask)
├── reporting_flask.py      # Reporting API (Flask)
├── processor/
│   └── worker.py            # Background event processor
├── db.py                    # Database schema and connection
├── simple_queue.py          # File-based queue implementation
├── test_system.py           # Automated system test
├── requirements.txt         # Python dependencies
└── README.md                # This file
```
