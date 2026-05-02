-- satellite-telemetry-pipeline/docker/init-db.sql

-- Enable TimescaleDB extension if not already enabled
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

CREATE TABLE IF NOT EXISTS telemetry (
    time TIMESTAMPTZ NOT NULL,
    satellite_id TEXT NOT NULL,
    parameter TEXT NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    unit TEXT NOT NULL,
    status TEXT DEFAULT 'VALID'
);

-- Convert to hypertable partitioned by 'time'
SELECT create_hypertable('telemetry', 'time', if_not_exists => TRUE);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_telemetry_satellite_id ON telemetry (satellite_id, time DESC);
CREATE INDEX IF NOT EXISTS idx_telemetry_parameter ON telemetry (parameter, time DESC);
