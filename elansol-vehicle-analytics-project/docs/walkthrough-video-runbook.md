# Application walkthrough runbook (4-6 minutes)

Keep your camera on. Record at 1080p if possible, and keep this document open as a cue sheet.

## 1. Architecture (45 seconds)

Show the diagram in the README. Explain: a looped MP4 is published to MediaMTX as RTSP; DeepStream pulls it, applies PGIE -> NvDCF tracker -> SGIE; only a newly crossing stable track becomes a PostgreSQL event; FastAPI exposes read-only analytics to React.

## 2. Core code (90 seconds)

Show `app/deepstream_app.py`:

1. The GStreamer elements and configs in `main()`.
2. `classifier_color()` reading the SGIE label attached to the object metadata.
3. `osd_sink_probe()` using the tracker object ID and bbox centre.
4. `LineCounter.update()` enforcing one event per ID.
5. `AsyncEventStore`, which takes inserts off the streaming thread.

## 3. Live demo (2-3 minutes)

1. Run `docker compose up -d` and show `http://localhost:5173`.
2. Start the traffic clip publisher with `scripts/publish_sample.ps1`.
3. Start DeepStream with `scripts/run_deepstream.ps1` and show its `counted vehicle=...` logs.
4. Refresh the dashboard naturally; point out total, color cards, and the newest row.
5. Optionally query the recent rows in PostgreSQL to demonstrate persistence.

## Recording checks

- Never claim a model was trained if it was downloaded or supplied.
- Ensure model class IDs and labels shown match your actual artifacts.
- Ensure the RTSP URL and dashboard show events in the recording.
