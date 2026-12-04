from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class EventCreate(BaseModel):
    camera_id: str = Field(min_length=1, max_length=64)
    stream_session_id: str = Field(min_length=1, max_length=96)
    vehicle_id: int = Field(ge=0)
    vehicle_type: str = Field(default="unknown", max_length=32)
    vehicle_color: str = Field(default="unknown", max_length=32)
    confidence: float | None = Field(default=None, ge=0, le=1)
    direction: Literal["IN", "OUT"]
    boundary_id: str = Field(min_length=1, max_length=64)
    event_type: str = Field(default="LINE_CROSSING", max_length=32)
    source: Literal["DEEPSTREAM", "DEMO"] = "DEEPSTREAM"
    occurred_at: datetime

class EventRead(EventCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime

class SummaryRead(BaseModel):
    total_vehicles: int
    demo_events: int
    deepstream_events: int
