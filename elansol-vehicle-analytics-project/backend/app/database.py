"""Database engine and request-scoped SQLAlchemy sessions."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "")
if not DATABASE_URL:
    # The app can start to provide a useful health error, but data endpoints require configuration.
    DATABASE_URL = "postgresql+psycopg://invalid:invalid@localhost:5432/vehicle_analytics"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
