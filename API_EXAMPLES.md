# API Usage Examples

## POST /event - Ingest analytics events

### Example 1: Page view event
```powershell
curl.exe -X POST http://localhost:8000/event -H "Content-Type: application/json" -d '{
  "site_id": "site-abc-123",
  "event_type": "page_view",
  "path": "/pricing",
  "user_id": "user-xyz-789",
  "timestamp": "2025-11-12T19:30:01Z"
}'
```

### Example 2: Another page view
```powershell
curl.exe -X POST http://localhost:8000/event -H "Content-Type: application/json" -d '{
  "site_id": "site-abc-123",
  "event_type": "page_view",
  "path": "/blog/post-1",
  "user_id": "user-abc-456",
  "timestamp": "2025-11-12T20:15:00Z"
}'
```

### Example 3: Homepage visit
```powershell
curl.exe -X POST http://localhost:8000/event -H "Content-Type: application/json" -d '{
  "site_id": "site-abc-123",
  "event_type": "page_view",
  "path": "/",
  "user_id": "user-def-222",
  "timestamp": "2025-11-12T21:00:00Z"
}'
```

## GET /stats - Query aggregated statistics

### Example 1: Stats for specific site and date
```powershell
curl.exe "http://localhost:8001/stats?site_id=site-abc-123&date_str=2025-11-12"
```

### Example 2: Stats for specific site (all dates)
```powershell
curl.exe "http://localhost:8001/stats?site_id=site-abc-123"
```

## Expected Response Formats

### POST /event response:
```json
{
  "status": "accepted"
}
```

### GET /stats response:
```json
{
  "site_id": "site-abc-123",
  "date": "2025-11-12",
  "total_views": 4,
  "unique_users": 3,
  "top_paths": [
    {"path": "/pricing", "views": 2},
    {"path": "/blog/post-1", "views": 1},
    {"path": "/", "views": 1}
  ]
}
```
