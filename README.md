# Website Analytics Ingestion + Reporting

This repository implements a backend to ingest website analytics events very quickly, process them asynchronously, and provide aggregated reporting.

## Architecture

**Three-Service Design:**

1. **Ingestion API** (`ingestion_flask.py`) — Flask service that validates incoming events and pushes them into a queue. Returns immediately after enqueueing (very fast, non-blocking).
2. **Processor Worker** (`processor/worker.py`) — Background worker that pulls events from the queue and writes them to the database (SQLite by default).
3. **Reporting API** (`reporting_flask.py`) — Flask service that reads aggregated stats from the database and returns JSON summaries.

```
┌──────────┐     POST /event      ┌──────────────────┐
│  Client  │ ─────────────────────>│  Ingestion API   │
└──────────┘                       │  (Port 8000)     │
                                   └────────┬─────────┘
                                            │ Push to Queue
                                            ▼
                                   ┌─────────────────┐
                                   │  Queue Layer    │
                                   │ (File/Redis)    │
                                   └────────┬────────┘
                                            │ Pull from Queue
                                            ▼
                                   ┌─────────────────┐
                                   │   Processor     │
                                   │   Worker        │
                                   └────────┬────────┘
                                            │ Write Events
                                            ▼
┌──────────┐     GET /stats       ┌─────────────────┐
│  Client  │ ─────────────────────>│ Reporting API   │
└──────────┘                       │ (Port 8001)     │
                                   └────────┬────────┘
                                            │ Read Stats
                                            ▼
                                   ┌─────────────────┐
                                   │   SQLite DB     │
                                   │   (events.db)   │
                                   └─────────────────┘
```

### Architecture Decision: Asynchronous Processing with Queue

**Why Use a Queue?**

The primary requirement is that the ingestion endpoint must be **extremely fast** and not block the client while writing to the database. This is achieved through a queue-based asynchronous architecture:

1. **Decoupling**: The queue decouples the ingestion API from database writes. The API only needs to validate input and push to the queue (a fast, in-memory operation), then immediately return success to the client.

2. **Non-blocking**: Database writes are slow (especially under high load). By moving this work to a background worker, the ingestion API remains fast and responsive.

3. **Scalability**: 
   - Multiple ingestion API instances can push to the same queue
   - Multiple processor workers can pull from the queue in parallel
   - This allows horizontal scaling of both ingestion and processing

4. **Reliability**: If the database is temporarily unavailable, events remain in the queue and can be processed when the database recovers.

**Queue Implementation Options:**

- **File-based Queue (Default)**: For local development and testing. Uses the filesystem to store events as JSON files. Simple, no dependencies, works out of the box.
  
- **Redis Queue (Production)**: Enable with `USE_REDIS=true`. Redis provides:
  - In-memory performance (microsecond latency)
  - Built-in persistence options
  - Battle-tested reliability
  - Native support for blocking pop operations (`BRPOP`)
  - Easy to run in HA mode for production

The file-based queue uses a simple FIFO approach where events are written as timestamped JSON files and consumed in order. This is sufficient for development but Redis is recommended for production use.

## Database Schema

The system uses a single table to store all analytics events. SQLite is used by default for simplicity, but the system supports any database via SQLAlchemy (PostgreSQL, MySQL, etc.).

**Table: `events`**

| Column       | Type     | Constraints           | Description                           |
|-------------|----------|-----------------------|---------------------------------------|
| `id`        | INTEGER  | PRIMARY KEY, AUTO_INCREMENT | Unique event identifier              |
| `site_id`   | TEXT     | NOT NULL, INDEXED     | Identifier for the website/app        |
| `event_type`| TEXT     | NOT NULL              | Type of event (e.g., "page_view")     |
| `path`      | TEXT     | NULLABLE              | URL path visited                      |
| `user_id`   | TEXT     | NULLABLE              | Identifier for the user               |
| `timestamp` | DATETIME | NOT NULL              | When the event occurred (UTC)         |

**Schema Diagram:**

```
┌─────────────────────────────────────┐
│            events                   │
├─────────────────────────────────────┤
│ id          INTEGER PK AUTO         │
│ site_id     TEXT NOT NULL (INDEX)   │
│ event_type  TEXT NOT NULL           │
│ path        TEXT                    │
│ user_id     TEXT                    │
│ timestamp   DATETIME NOT NULL       │
└─────────────────────────────────────┘
```

**Index Strategy:**
- `site_id` is indexed to support fast filtering in the reporting queries
- Consider adding composite indexes on `(site_id, timestamp)` for production to optimize date-range queries

**Example Data:**

```sql
INSERT INTO events (site_id, event_type, path, user_id, timestamp)
VALUES ('site-abc-123', 'page_view', '/pricing', 'user-xyz-789', '2025-11-12 19:30:01');
```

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

Accepts and enqueues analytics events. Returns immediately without waiting for database write.

**Endpoint:** `POST http://localhost:8000/event`

**Required Fields:**
- `site_id` (string): Identifier for the website or app
- `event_type` (string): Type of event being tracked
- `timestamp` (ISO 8601 datetime): When the event occurred

**Optional Fields:**
- `path` (string): URL path that was visited
- `user_id` (string): Identifier for the user

**Example Request (PowerShell):**
```powershell
curl.exe -X POST http://localhost:8000/event -H "Content-Type: application/json" -d '{
  \"site_id\": \"site-abc-123\",
  \"event_type\": \"page_view\",
  \"path\": \"/pricing\",
  \"user_id\": \"user-xyz-789\",
  \"timestamp\": \"2025-11-12T19:30:01Z\"
}'
```

**Example Request (Bash/Linux):**
```bash
curl -X POST http://localhost:8000/event \
  -H "Content-Type: application/json" \
  -d '{
    "site_id": "site-abc-123",
    "event_type": "page_view",
    "path": "/pricing",
    "user_id": "user-xyz-789",
    "timestamp": "2025-11-12T19:30:01Z"
  }'
```

**Success Response (200 OK):**
```json
{
  "status": "accepted"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "site_id and event_type are required"
}
```

### GET /stats (Reporting)

Returns aggregated analytics for a given site and optional date range.

**Endpoint:** `GET http://localhost:8001/stats`

**Query Parameters:**
- `site_id` (required): The site identifier to query
- `date_str` (optional): Date in YYYY-MM-DD format to filter events

**Example Request - Specific Date (PowerShell):**
```powershell
curl.exe "http://localhost:8001/stats?site_id=site-abc-123&date_str=2025-11-12"
```

**Example Request - All Dates (PowerShell):**
```powershell
curl.exe "http://localhost:8001/stats?site_id=site-abc-123"
```

**Example Request (Bash/Linux):**
```bash
curl "http://localhost:8001/stats?site_id=site-abc-123&date_str=2025-11-12"
```

**Success Response (200 OK):**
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

**Response Fields:**
- `site_id`: The requested site identifier
- `date`: The date filter applied (or null if querying all dates)
- `total_views`: Total number of events
- `unique_users`: Count of distinct user_id values
- `top_paths`: Array of top 10 most visited paths with view counts

**Error Response (400 Bad Request):**
```json
{
  "error": "site_id parameter is required"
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
