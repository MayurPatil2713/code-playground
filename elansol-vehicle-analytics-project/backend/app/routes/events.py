from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import VehicleEvent
from ..schemas import EventCreate, EventRead

router = APIRouter(prefix="/api/events", tags=["events"])

@router.get("", response_model=list[EventRead])
def list_events(camera_id: str | None = None, from_time: datetime | None = None, to_time: datetime | None = None, limit: int = Query(25, ge=1, le=200), db: Session = Depends(get_db)):
    statement = select(VehicleEvent).order_by(VehicleEvent.occurred_at.desc()).limit(limit)
    if camera_id: statement = statement.where(VehicleEvent.camera_id == camera_id)
    if from_time: statement = statement.where(VehicleEvent.occurred_at >= from_time)
    if to_time: statement = statement.where(VehicleEvent.occurred_at <= to_time)
    return db.scalars(statement).all()

@router.get("/{event_id}", response_model=EventRead)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.get(VehicleEvent, event_id)
    if not event: raise HTTPException(404, "Event not found")
    return event

@router.post("", response_model=EventRead, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db)):
    event = VehicleEvent(**payload.model_dump())
    db.add(event)
    try:
        db.commit(); db.refresh(event)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate crossing event for this stream session")
    return event
