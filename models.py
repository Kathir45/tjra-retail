from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class EventIn(BaseModel):
    site_id: str = Field(...)
    event_type: str = Field(...)
    path: Optional[str] = None
    user_id: Optional[str] = None
    timestamp: datetime = Field(...)
