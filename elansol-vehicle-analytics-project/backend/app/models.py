from datetime import datetime
from sqlalchemy import BigInteger, CheckConstraint, DateTime, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class VehicleEvent(Base):
    __tablename__ = "vehicle_events"
    __table_args__ = (
        UniqueConstraint("camera_id", "stream_session_id", "vehicle_id", "boundary_id", "direction", "event_type", name="uq_vehicle_crossing"),
        CheckConstraint("direction IN ('IN', 'OUT')", name="ck_direction"),
        CheckConstraint("source IN ('DEEPSTREAM', 'DEMO')", name="ck_source"),
    )
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    camera_id: Mapped[str] = mapped_column(String(64), nullable=False)
    stream_session_id: Mapped[str] = mapped_column(String(96), nullable=False)
    vehicle_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")
    vehicle_color: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")
    confidence: Mapped[float | None] = mapped_column(Numeric(5, 4))
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    boundary_id: Mapped[str] = mapped_column(String(64), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False, default="LINE_CROSSING")
    source: Mapped[str] = mapped_column(String(16), nullable=False, default="DEEPSTREAM")
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
