-- PostgreSQL schema for real DeepStream crossing events and explicitly-labelled demo events.
CREATE TABLE IF NOT EXISTS vehicle_events (
    id BIGSERIAL PRIMARY KEY,
    camera_id VARCHAR(64) NOT NULL,
    stream_session_id VARCHAR(96) NOT NULL,
    vehicle_id BIGINT NOT NULL CHECK (vehicle_id >= 0),
    vehicle_type VARCHAR(32) NOT NULL DEFAULT 'unknown',
    vehicle_color VARCHAR(32) NOT NULL DEFAULT 'unknown',
    confidence NUMERIC(5,4) CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1),
    direction VARCHAR(8) NOT NULL CHECK (direction IN ('IN', 'OUT')),
    boundary_id VARCHAR(64) NOT NULL,
    event_type VARCHAR(32) NOT NULL DEFAULT 'LINE_CROSSING',
    source VARCHAR(16) NOT NULL DEFAULT 'DEEPSTREAM' CHECK (source IN ('DEEPSTREAM', 'DEMO')),
    occurred_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_vehicle_crossing UNIQUE
      (camera_id, stream_session_id, vehicle_id, boundary_id, direction, event_type)
);

CREATE INDEX IF NOT EXISTS idx_vehicle_events_occurred_at ON vehicle_events (occurred_at DESC);
CREATE INDEX IF NOT EXISTS idx_vehicle_events_camera_time ON vehicle_events (camera_id, occurred_at DESC);
CREATE INDEX IF NOT EXISTS idx_vehicle_events_source ON vehicle_events (source);
