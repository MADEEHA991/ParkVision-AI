import json

from pathlib import Path

from backend.parking_history import (
    save_parking_result,
    HISTORY_FILE
)

from database.db_connection import get_connection


TEST_IMAGE = "__parking_sqlite_test__.jpg"

# Preserve the original JSON file exactly.
original_json = (
    HISTORY_FILE.read_bytes()
    if HISTORY_FILE.exists()
    else None
)

test_timestamp = None

try:
    test_result = {
        "total": 10,
        "occupied": 6,
        "available": 4,
        "occupancy_percentage": 60.0
    }

    record = save_parking_result(
        test_result,
        TEST_IMAGE
    )

    test_timestamp = record["date_time"]

    print("1. Parking history saved.")

    # Verify SQLite.
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT *
            FROM parking_records
            WHERE recorded_at = ?
              AND image_name = ?
            """,
            (test_timestamp, TEST_IMAGE)
        ).fetchone()

        assert row is not None
        assert row["total_spaces"] == 10
        assert row["occupied_spaces"] == 6
        assert row["available_spaces"] == 4

        print("2. SQLite verification successful.")

    finally:
        connection.close()

    # Verify JSON.
    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        history = json.load(file)

    assert any(
        item["date_time"] == test_timestamp
        and item["image"] == TEST_IMAGE
        for item in history
    )

    print("3. JSON verification successful.")

finally:
    # Remove the temporary SQLite test record.
    connection = get_connection()

    try:
        connection.execute(
            """
            DELETE FROM parking_records
            WHERE image_name = ?
            """,
            (TEST_IMAGE,)
        )
        connection.commit()

    finally:
        connection.close()

    # Restore the original JSON file.
    if original_json is not None:
        HISTORY_FILE.write_bytes(original_json)
    elif HISTORY_FILE.exists():
        HISTORY_FILE.unlink()

    print("4. Temporary test data cleaned up.")

print("\nAll parking history tests passed!")