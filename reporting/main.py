"""Reporting API: aggregates events from DB and returns stats."""
from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from db import engine, events, init_db
from sqlalchemy import select, func
from datetime import datetime, date

app = FastAPI(title="Reporting API")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/stats")
def get_stats(site_id: str = Query(...), date_str: Optional[str] = Query(None)):
    # date_str should be YYYY-MM-DD
    conn = engine.connect()
    try:
        where_clause = (events.c.site_id == site_id)
        if date_str:
            try:
                d = datetime.fromisoformat(date_str).date()
            except Exception:
                raise HTTPException(status_code=400, detail="date must be YYYY-MM-DD")
            # between d 00:00 and next day
            start = datetime(d.year, d.month, d.day)
            end = start.replace(day=start.day + 1)
            where_clause = where_clause & (events.c.timestamp >= start) & (events.c.timestamp < end)

        # total views (count)
        total_q = select(func.count()).select_from(events).where(where_clause)
        total_views = conn.execute(total_q).scalar() or 0

        # unique users
        unique_q = select(func.count(func.distinct(events.c.user_id))).where(where_clause)
        unique_users = conn.execute(unique_q).scalar() or 0

        # top paths
        paths_q = (
            select(events.c.path, func.count().label("views"))
            .where(where_clause)
            .group_by(events.c.path)
            .order_by(func.count().desc())
            .limit(10)
        )
        rows = conn.execute(paths_q).all()
        top_paths = []
        for row in rows:
            top_paths.append({"path": row[0] or "(unknown)", "views": int(row[1])})

        result = {
            "site_id": site_id,
            "date": date_str or None,
            "total_views": int(total_views),
            "unique_users": int(unique_users),
            "top_paths": top_paths,
        }
        return result
    finally:
        conn.close()
