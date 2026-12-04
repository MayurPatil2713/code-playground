"""Insert clearly-labelled sample events for local dashboard development only."""
from datetime import datetime, timedelta, timezone
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))
from app.models import VehicleEvent

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise SystemExit("Set DATABASE_URL before running this seed script.")

now = datetime.now(timezone.utc)
demo = [("car", "white", "IN"), ("car", "black", "OUT"), ("truck", "blue", "IN"), ("bus", "yellow", "IN")]
engine = create_engine(DATABASE_URL)
with Session(engine) as session:
    for index, (vehicle_type, vehicle_color, direction) in enumerate(demo, start=1):
        session.add(VehicleEvent(camera_id="CAM_01", stream_session_id="DEMO_SESSION_001", vehicle_id=index,
            vehicle_type=vehicle_type, vehicle_color=vehicle_color, confidence=0.90 + index / 100,
            direction=direction, boundary_id="LINE_01", event_type="LINE_CROSSING", source="DEMO",
            occurred_at=now - timedelta(minutes=index)))
    session.commit()
print("Inserted 4 DEMO events. These are not AI inference results.")
