import sqlite3
from pathlib import Path

from app_paths import data_path, seed_user_file

# Use the existing database during development.
# In the packaged application, seed the original database into AppData.
DATABASE_PATH = seed_user_file(
    Path("database") / "parkvision.db"
)


def get_connection():
    """Create and return a SQLite database connection."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


def initialize_database():
    """Initialize the ParkVision-AI SQLite database."""

    connection = get_connection()

    try:
        connection.execute("PRAGMA journal_mode = WAL")

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS parking_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recorded_at TEXT NOT NULL,
                image_name TEXT,
                total_spaces INTEGER NOT NULL,
                occupied_spaces INTEGER NOT NULL,
                available_spaces INTEGER NOT NULL,
                occupancy_percentage REAL
            );

            CREATE TABLE IF NOT EXISTS traffic_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recorded_at TEXT NOT NULL,
                video_name TEXT,
                car_count INTEGER DEFAULT 0,
                bus_count INTEGER DEFAULT 0,
                truck_count INTEGER DEFAULT 0,
                motorcycle_count INTEGER DEFAULT 0,
                total_vehicles INTEGER DEFAULT 0,
                density TEXT,
                congestion TEXT,
                duration_seconds REAL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS road_damage_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_uid TEXT UNIQUE NOT NULL,
                reported_at TEXT NOT NULL,
                image_name TEXT,
                video_name TEXT,
                damage_type TEXT,
                total_detections INTEGER DEFAULT 0,
                detections_json TEXT,
                confidence REAL,
                local_image_path TEXT,
                local_video_path TEXT,
                cloudinary_image_public_id TEXT,
                cloudinary_image_url TEXT,
                cloudinary_video_public_id TEXT,
                cloudinary_video_url TEXT,
                firebase_document_id TEXT,
                sync_status TEXT DEFAULT 'pending',
                report_status TEXT DEFAULT 'reported'
            );

            CREATE TABLE IF NOT EXISTS repair_assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                assigned_team TEXT,
                assigned_at TEXT,
                expected_completion TEXT,
                completed_at TEXT,
                repair_status TEXT DEFAULT 'pending',
                remarks TEXT,
                FOREIGN KEY (report_id)
                    REFERENCES road_damage_reports(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS repair_evidence (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                evidence_type TEXT NOT NULL,
                local_file_path TEXT,
                cloudinary_public_id TEXT,
                cloudinary_url TEXT,
                uploaded_at TEXT NOT NULL,
                remarks TEXT,
                FOREIGN KEY (report_id)
                    REFERENCES road_damage_reports(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS sync_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_type TEXT NOT NULL,
                local_record_id INTEGER NOT NULL,
                operation TEXT DEFAULT 'create',
                sync_status TEXT DEFAULT 'pending',
                retry_count INTEGER DEFAULT 0,
                last_error TEXT,
                created_at TEXT NOT NULL,
                synced_at TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_road_reports_date
            ON road_damage_reports(reported_at);

            CREATE INDEX IF NOT EXISTS idx_road_reports_status
            ON road_damage_reports(report_status);

            CREATE INDEX IF NOT EXISTS idx_sync_queue_status
            ON sync_queue(sync_status);
        """)

        connection.commit()
        print("ParkVision-AI SQLite database initialized successfully.")
        print(f"Database location: {DATABASE_PATH}")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
