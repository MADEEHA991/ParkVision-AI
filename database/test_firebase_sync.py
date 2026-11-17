from uuid import uuid4

from backend.road_damage_history import RoadDamageHistory
from database.db_connection import get_connection
from database.firebase_connection import connect_firebase
from database.firebase_sync import sync_pending_reports


TEST_IMAGE = f"__firebase_sync_test_{uuid4().hex}.jpg"

history_manager = RoadDamageHistory()
history_file = history_manager.history_path

# Preserve existing JSON history.
original_json = history_file.read_bytes()

try:
    # Check that no real reports are waiting for synchronization.
    connection = get_connection()

    try:
        pending = connection.execute(
            """
            SELECT COUNT(*)
            FROM sync_queue
            WHERE record_type = 'road_damage_report'
              AND sync_status IN ('pending', 'failed')
            """
        ).fetchone()[0]

    finally:
        connection.close()

    if pending:
        raise RuntimeError(
            "Existing reports are waiting for synchronization. "
            "Test stopped to protect real project data."
        )

    # Create one temporary road-damage report.
    test_result = {
        "image": TEST_IMAGE,
        "total_detections": 1,
        "detections": [
            {
                "class": "pothole",
                "confidence": 0.95,
                "box": [10, 20, 100, 120]
            }
        ],
        "saved_image": None
    }

    history_manager.save_record(test_result)

    print("1. Temporary report created.")

    # Retrieve the temporary report UID.
    connection = get_connection()

    try:
        report = connection.execute(
            """
            SELECT id, report_uid
            FROM road_damage_reports
            WHERE image_name = ?
            """,
            (TEST_IMAGE,)
        ).fetchone()

        assert report is not None

        report_id = report["id"]
        report_uid = report["report_uid"]

    finally:
        connection.close()

    print("2. Temporary report found in SQLite.")

    # Synchronize only one report.
    summary = sync_pending_reports(limit=1)

    assert summary["total"] == 1
    assert summary["synced"] == 1
    assert summary["failed"] == 0

    print("3. Firebase synchronization successful.")

    # Verify the Firestore document.
    db = connect_firebase()

    document = (
        db.collection("road_damage_reports")
        .document(report_uid)
        .get()
    )

    assert document.exists

    cloud_data = document.to_dict()

    assert cloud_data["report_uid"] == report_uid
    assert cloud_data["total_detections"] == 1

    print("4. Firestore document verification successful.")

    # Verify local SQLite synchronization status.
    connection = get_connection()

    try:
        local_report = connection.execute(
            """
            SELECT firebase_document_id, sync_status
            FROM road_damage_reports
            WHERE id = ?
            """,
            (report_id,)
        ).fetchone()

        queue_record = connection.execute(
            """
            SELECT sync_status, retry_count
            FROM sync_queue
            WHERE local_record_id = ?
              AND record_type = 'road_damage_report'
            """,
            (report_id,)
        ).fetchone()

        assert local_report["sync_status"] == "synced"
        assert local_report["firebase_document_id"] == report_uid
        assert queue_record["sync_status"] == "synced"

    finally:
        connection.close()

    print("5. SQLite synchronization verification successful.")

finally:
    # Remove only this test's Firestore document.
    connection = get_connection()

    try:
        test_reports = connection.execute(
            """
            SELECT id, report_uid
            FROM road_damage_reports
            WHERE image_name = ?
            """,
            (TEST_IMAGE,)
        ).fetchall()

        for report in test_reports:
            try:
                db = connect_firebase()
                (
                    db.collection("road_damage_reports")
                    .document(report["report_uid"])
                    .delete()
                )
            except Exception as error:
                print(
                    "Warning: Could not remove temporary "
                    f"Firestore document: {type(error).__name__}"
                )

            connection.execute(
                """
                DELETE FROM sync_queue
                WHERE record_type = 'road_damage_report'
                  AND local_record_id = ?
                """,
                (report["id"],)
            )

            connection.execute(
                """
                DELETE FROM road_damage_reports
                WHERE id = ?
                """,
                (report["id"],)
            )

        connection.commit()

    finally:
        connection.close()

    # Restore the original JSON history.
    history_file.write_bytes(original_json)

    print("6. Temporary test data cleanup completed.")

print("\nAll Firebase synchronization tests passed!")