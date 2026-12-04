"""FastAPI service exposing only PostgreSQL-backed vehicle analytics."""
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from .database import SessionLocal
from .routes import analytics, events

app = FastAPI(title="Vehicle Analytics API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","), allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
app.include_router(analytics.router)
app.include_router(events.router)

@app.get("/api/health")
def health():
    try:
        with SessionLocal() as db: db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except SQLAlchemyError as exc:
        raise HTTPException(503, detail={"status": "degraded", "database": "unavailable", "reason": str(exc.__class__.__name__)})
