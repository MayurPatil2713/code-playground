CREATE TABLE IF NOT EXISTS vehicle_events (
    id BIGSERIAL PRIMARY KEY,
    vehicle_id BIGINT NOT NULL,
    color VARCHAR(32) NOT NULL,
    direction VARCHAR(16) NOT NULL CHECK (direction IN ('IN', 'OUT')),
    crossed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    source_id VARCHAR(64) NOT NULL DEFAULT 'traffic-cam-01',
    confidence REAL,
    bbox_left REAL,
    bbox_top REAL,
    bbox_width REAL,
    bbox_height REAL
);
CREATE INDEX IF NOT EXISTS idx_vehicle_events_crossed_at ON vehicle_events (crossed_at DESC);
CREATE INDEX IF NOT EXISTS idx_vehicle_events_color ON vehicle_events (color);
