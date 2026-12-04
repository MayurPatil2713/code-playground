"""Small read-only API: the dashboard never talks to PostgreSQL directly."""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from psycopg_pool import AsyncConnectionPool

DATABASE_URL = os.environ["DATABASE_URL"]
pool = AsyncConnectionPool(conninfo=DATABASE_URL, open=False)

@asynccontextmanager
async def lifespan(_: FastAPI):
    await pool.open()
    yield
    await pool.close()

app = FastAPI(title="Vehicle Analytics API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "*").split(","), allow_methods=["GET"], allow_headers=["*"])

async def rows(sql, parameters=()):
    async with pool.connection() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(sql, parameters)
            columns = [item.name for item in cursor.description]
            return [dict(zip(columns, row)) for row in await cursor.fetchall()]

@app.get("/health")
async def health(): return {"status": "ok"}

@app.get("/api/summary")
async def summary():
    result = await rows("""SELECT COUNT(*)::int AS total, COALESCE(json_object_agg(color, count), '{}'::json) AS by_color
        FROM (SELECT color, COUNT(*)::int AS count FROM vehicle_events GROUP BY color) colors""")
    return result[0] if result else {"total": 0, "by_color": {}}

@app.get("/api/events")
async def events(limit: int = Query(25, ge=1, le=200)):
    return await rows("""SELECT id, vehicle_id, color, direction, crossed_at, source_id, confidence
        FROM vehicle_events ORDER BY crossed_at DESC LIMIT %s""", (limit,))
