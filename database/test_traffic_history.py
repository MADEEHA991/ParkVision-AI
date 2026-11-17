import json

from backend.traffic_history import (
    save_traffic_result,
    HISTORY_FILE
)

from database.db_connection import get_connection


TEST_VIDEO = "__traffic_sqlite_test__.mp4"

# Preserve the original JSON file.
original_json = (
    HISTORY_FILE.read_bytes()
    if HISTORY_FILE.exists()
    else None
)

test_timestamp = None

try:
    record = save_traffic_result(
        video_name=TEST_VIDEO,
        vehicle_counts={
            "car": 10,
            "bus": 2,
            "truck": 3,
            "motorcycle": 5
        },
        total_vehicles=20,
        density="High",
        congestion="Heavy",
        duration_seconds=30
    )

    test_timestamp = record["date_time"]

    print("1. Traffic history saved.")

    # Verify SQLite.
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT *
            FROM traffic_records
            WHERE recorded_at = ?
              AND video_name = ?
            """,
            (test_timestamp, TEST_VIDEO)
        ).fetchone()

        assert row is not None
        assert row["car_count"] == 10
        assert row["bus_count"] == 2
        assert row["truck_count"] == 3
        assert row["motorcycle_count"] == 5
        assert row["total_vehicles"] == 20

        print("2. SQLite verification successful.")

    finally:
        connection.close()

    # Verify JSON.
    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        history = json.load(file)

    assert any(
        item["date_time"] == test_timestamp
        and item["video_name"] == TEST_VIDEO
        for item in history
    )

    print("3. JSON verification successful.")

finally:
    # Remove temporary SQLite test record.
    connection = get_connection()

    try:
        connection.execute(
            """
            DELETE FROM traffic_records
            WHERE video_name = ?
            """,
            (TEST_VIDEO,)
        )
        connection.commit()

    finally:
        connection.close()

    # Restore original JSON history.
    if original_json is not None:
        HISTORY_FILE.write_bytes(original_json)
    elif HISTORY_FILE.exists():
        HISTORY_FILE.unlink()

    print("4. Temporary test data cleaned up.")

print("\nAll traffic history tests passed!")