from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import VehicleEvent
from ..services.analytics import grouped_counts, summary
from ..schemas import SummaryRead

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/summary", response_model=SummaryRead)
def get_summary(db: Session = Depends(get_db)): return summary(db)

@router.get("/colors")
def colors(db: Session = Depends(get_db)): return grouped_counts(db, VehicleEvent.vehicle_color)

@router.get("/types")
def types(db: Session = Depends(get_db)): return grouped_counts(db, VehicleEvent.vehicle_type)

@router.get("/directions")
def directions(db: Session = Depends(get_db)): return grouped_counts(db, VehicleEvent.direction)
