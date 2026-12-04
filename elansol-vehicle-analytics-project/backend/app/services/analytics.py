from sqlalchemy import func, select
from sqlalchemy.orm import Session
from ..models import VehicleEvent

def grouped_counts(db: Session, field):
    rows = db.execute(select(field, func.count(VehicleEvent.id)).group_by(field).order_by(func.count(VehicleEvent.id).desc())).all()
    return [{"label": label, "count": count} for label, count in rows]

def summary(db: Session):
    total = db.scalar(select(func.count(VehicleEvent.id))) or 0
    demo = db.scalar(select(func.count(VehicleEvent.id)).where(VehicleEvent.source == "DEMO")) or 0
    return {"total_vehicles": total, "demo_events": demo, "deepstream_events": total - demo}
