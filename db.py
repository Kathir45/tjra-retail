from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, DateTime
from sqlalchemy.sql import func
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./events.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
metadata = MetaData()

events = Table(
    "events",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("site_id", String, nullable=False, index=True),
    Column("event_type", String, nullable=False),
    Column("path", String, nullable=True),
    Column("user_id", String, nullable=True),
    Column("timestamp", DateTime, nullable=False),
)

def init_db():
    metadata.create_all(engine)
