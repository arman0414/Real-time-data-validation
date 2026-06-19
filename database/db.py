import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from flask import current_app, has_app_context

from config.settings import Settings


def utc_now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_database_path():
    if has_app_context():
        return current_app.config["DATABASE_PATH"]
    return Settings.DATABASE_PATH


def get_connection():
    connection = sqlite3.connect(get_database_path())
    connection.row_factory = sqlite3.Row
    return connection


def init_db(app=None):
    database_path = app.config["DATABASE_PATH"] if app else Settings.DATABASE_PATH
    schema_path = Path(__file__).with_name("schema.sql")
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(database_path) as connection:
        connection.executescript(schema_path.read_text())


def create_file_record(filename):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO files (filename, status, uploaded_at)
            VALUES (?, 'queued', ?)
            """,
            (filename, utc_now_iso()),
        )
        return cursor.lastrowid


def update_file_status(file_id, status, error_message=None, processed=False):
    processed_at = utc_now_iso() if processed else None
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE files
            SET status = ?,
                error_message = ?,
                processed_at = COALESCE(?, processed_at)
            WHERE id = ?
            """,
            (status, error_message, processed_at, file_id),
        )


def update_file_counts(file_id, total_records, valid_records, invalid_records):
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE files
            SET total_records = ?,
                valid_records = ?,
                invalid_records = ?,
                processed_at = ?,
                status = 'completed',
                error_message = NULL
            WHERE id = ?
            """,
            (total_records, valid_records, invalid_records, utc_now_iso(), file_id),
        )


def insert_valid_records(records):
    if not records:
        return

    now = utc_now_iso()
    values = [
        (
            record["file_id"],
            record["site_id"],
            record["employee_id"],
            record["department"],
            record["hours_worked"],
            record["shift_date"],
            record["incident_count"],
            now,
        )
        for record in records
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO valid_records (
                file_id, site_id, employee_id, department, hours_worked,
                shift_date, incident_count, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            values,
        )


def insert_invalid_records(records):
    if not records:
        return

    now = utc_now_iso()
    values = [
        (
            record["file_id"],
            record["row_number"],
            record["error_reason"],
            record["raw_data"],
            now,
        )
        for record in records
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT INTO invalid_records (file_id, row_number, error_reason, raw_data, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            values,
        )


def get_file_record(file_id):
    with get_connection() as connection:
        row = connection.execute("SELECT * FROM files WHERE id = ?", (file_id,)).fetchone()
        return dict(row) if row else None


def get_invalid_records_for_file(file_id):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT row_number, error_reason
            FROM invalid_records
            WHERE file_id = ?
            ORDER BY row_number ASC, id ASC
            """,
            (file_id,),
        ).fetchall()
        return [dict(row) for row in rows]
