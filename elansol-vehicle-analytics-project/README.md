# Elansol Real-Time Vehicle Analytics

End-to-end vehicle analytics MVP with PostgreSQL, FastAPI, React, MediaMTX configuration, and prepared NVIDIA DeepStream integration.

## Status

| Capability | Status |
| --- | --- |
| PostgreSQL schema, deduplication and seed data | Implemented; PostgreSQL is not installed locally |
| FastAPI and SQLAlchemy API | Implemented; runtime test pending PostgreSQL and dependencies |
| React dashboard | Implemented; build pending npm dependencies |
| MediaMTX, FFmpeg and VLC setup | Documented; tools are not installed locally |
| DeepStream PGIE, SGIE, NvDCF and line counter | Prepared; GPU execution pending |
| Live DeepStream inference | Pending - this laptop has no NVIDIA GPU |
| Duplicate crossing state machine | Tested locally - passed |

`source=DEMO` data is exclusively for dashboard development and must never be presented as live AI inference.

## Architecture

`MP4 / camera -> FFmpeg -> MediaMTX -> DeepStream GPU pipeline -> PostgreSQL -> FastAPI -> React`

The DeepStream graph is `nvstreammux -> primary nvinfer -> NvDCF nvtracker -> crop-based secondary nvinfer -> line crossing probe`.

## Layout

- `backend/` - FastAPI, SQLAlchemy and API routes.
- `database/` - PostgreSQL schema and labelled demo seed data.
- `frontend/` - React/Vite dashboard.
- `mediamtx/` - RTSP configuration and publishing instructions.
- `deepstream/` - GPU-only DeepStream source/configuration templates.
- `docs/` - architecture and test report.
- `tests/` - line-crossing test.

## Database setup

Create a role, database, and schema with the commands documented in `database/schema.sql`. Copy `backend/.env.example` to `backend/.env` and set a real local `DATABASE_URL`; never commit it. The database uniqueness rule includes camera, stream session, tracker ID, boundary, direction and event type, allowing IDs to be reused safely after a stream restart.

## Run locally

Backend: create a Python virtual environment in `backend`, install `backend/requirements.txt`, configure `.env`, then run `uvicorn app.main:app --reload --port 8000`.

Frontend: run `npm install` followed by `npm run dev` from `frontend`.

Seed data: set `DATABASE_URL` and run `python database/seed_demo_data.py`. Seeded records carry `source=DEMO`.

## Streaming and DeepStream

See [`mediamtx/README.md`](mediamtx/README.md) for FFmpeg/VLC instructions and [`deepstream/README.md`](deepstream/README.md) for DeepStream prerequisites. GPU execution cannot be performed on this Intel-only laptop.

## Testing

Run `python -m pytest tests\test_line_counter.py -q` after installing backend dependencies. See [`docs/testing.md`](docs/testing.md) for verified results and pending tests.

## Video guides

- `docs/introduction-video-script.md`
- `docs/walkthrough-video-runbook.md`
