"""Flask-based reporting service - aggregated stats."""
from flask import Flask, request, jsonify
from db import engine, events, init_db
from sqlalchemy import select, func
from datetime import datetime

app = Flask(__name__)

# Initialize DB on startup
init_db()


@app.route("/stats", methods=["GET"])
def get_stats():
    site_id = request.args.get("site_id")
    date_str = request.args.get("date_str")
    
    if not site_id:
        return jsonify({"error": "site_id parameter is required"}), 400
    
    conn = engine.connect()
    try:
        where_clause = (events.c.site_id == site_id)
        if date_str:
            try:
                d = datetime.fromisoformat(date_str).date()
            except Exception:
                return jsonify({"error": "date must be YYYY-MM-DD"}), 400
            # between d 00:00 and next day
            from datetime import timedelta
            start = datetime(d.year, d.month, d.day)
            end = start + timedelta(days=1)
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
        return jsonify(result), 200
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
