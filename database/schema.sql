CREATE TABLE IF NOT EXISTS anpr_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    track_id INTEGER NOT NULL,
    plate_text TEXT,
    ocr_confidence REAL,
    final_score REAL,
    status TEXT,
    vehicle_crop_path TEXT,
    plate_crop_path TEXT
);
CREATE INDEX IF NOT EXISTS idx_timestamp ON anpr_logs (timestamp);
CREATE INDEX IF NOT EXISTS idx_track_id ON anpr_logs (track_id);
