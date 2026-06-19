CREATE TABLE IF NOT EXISTS files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('queued', 'processing', 'completed', 'failed')),
    uploaded_at TEXT NOT NULL,
    processed_at TEXT,
    total_records INTEGER NOT NULL DEFAULT 0,
    valid_records INTEGER NOT NULL DEFAULT 0,
    invalid_records INTEGER NOT NULL DEFAULT 0,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS valid_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_id INTEGER NOT NULL,
    site_id TEXT NOT NULL,
    employee_id TEXT NOT NULL,
    department TEXT NOT NULL,
    hours_worked REAL NOT NULL,
    shift_date TEXT NOT NULL,
    incident_count INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (file_id) REFERENCES files (id)
);

CREATE TABLE IF NOT EXISTS invalid_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_id INTEGER NOT NULL,
    row_number INTEGER NOT NULL,
    error_reason TEXT NOT NULL,
    raw_data TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (file_id) REFERENCES files (id)
);

CREATE INDEX IF NOT EXISTS idx_valid_records_file_id ON valid_records(file_id);
CREATE INDEX IF NOT EXISTS idx_invalid_records_file_id ON invalid_records(file_id);
