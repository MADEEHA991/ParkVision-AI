import json
import sqlite3
from pathlib import Path
from datetime import datetime

from database.db_connection import get_connection


PROJECT_DIR = Path(__file__).resolve().parent.parent

HISTORY_FILE = PROJECT_DIR / "data" / "parking_history.json"


def save_parking_result(result, image_path=None):
    """Save parking detection to JSON and SQLite."""

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)
    else:
        history = []

    if not isinstance(history, list):
        raise ValueError("Parking history must be a JSON list.")

    recorded_at = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    record = {
        "date_time": recorded_at,
        "image": Path(image_path).name if image_path else None,
        "total": int(result["total"]),
        "occupied": int(result["occupied"]),
        "available": int(result["available"]),
        "occupancy_percentage": float(
            result["occupancy_percentage"]
        )
    }

    # Save to SQLite first.
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO parking_records (
                recorded_at,
                image_name,
                total_spaces,
                occupied_spaces,
                available_spaces,
                occupancy_percentage
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                record["date_time"],
                record["image"],
                record["total"],
                record["occupied"],
                record["available"],
                record["occupancy_percentage"]
            )
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    # Preserve existing JSON history.
    history.append(record)

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)

    return record


def load_parking_history():

    if not HISTORY_FILE.exists():
        return []

    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        history = json.load(file)

    if not isinstance(history, list):
        raise ValueError("Parking history must be a JSON list.")

    return history