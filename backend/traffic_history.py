import json
from pathlib import Path
from datetime import datetime

from database.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parent.parent
HISTORY_FILE = PROJECT_ROOT / "data" / "traffic_history.json"


def load_traffic_history():
    """Load previously saved traffic monitoring records."""

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not HISTORY_FILE.exists():
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            records = json.load(file)

        return records if isinstance(records, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def save_traffic_result(
    video_name,
    vehicle_counts,
    total_vehicles,
    density,
    congestion,
    duration_seconds=0
):
    """Save traffic results to SQLite and JSON."""

    record = {
        "date_time": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "video_name": Path(video_name).name,
        "vehicle_counts": {
            "car": int(vehicle_counts.get("car", 0)),
            "bus": int(vehicle_counts.get("bus", 0)),
            "truck": int(vehicle_counts.get("truck", 0)),
            "motorcycle": int(vehicle_counts.get("motorcycle", 0)),
        },
        "total_vehicles": int(total_vehicles),
        "density": str(density),
        "congestion": str(congestion),
        "duration_seconds": round(float(duration_seconds), 2),
    }

    # Save to SQLite.
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO traffic_records (
                recorded_at,
                video_name,
                car_count,
                bus_count,
                truck_count,
                motorcycle_count,
                total_vehicles,
                density,
                congestion,
                duration_seconds
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["date_time"],
                record["video_name"],
                record["vehicle_counts"]["car"],
                record["vehicle_counts"]["bus"],
                record["vehicle_counts"]["truck"],
                record["vehicle_counts"]["motorcycle"],
                record["total_vehicles"],
                record["density"],
                record["congestion"],
                record["duration_seconds"]
            )
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    # Preserve existing JSON history.
    records = load_traffic_history()
    records.append(record)

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

    return record