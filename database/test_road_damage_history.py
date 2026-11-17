import json

from backend.road_damage_history import RoadDamageHistory
from database.db_connection import get_connection


TEST_IMAGE = "__road_image_test__.jpg"
TEST_VIDEO = "__road_video_test__.mp4"

history_manager = RoadDamageHistory()
history_file = history_manager.history_path

# Preserve existing JSON history.
original_json = history_file.read_bytes()

test_report_ids = []

try:
    # Test image report.
    image_result = {
        "image": TEST_IMAGE,
        "total_detections": 2,
        "detections": [
            {
                "class": "pothole",
                "confidence": 0.91,
                "box": [10, 20, 100, 120]
            },
            {
                "class": "pothole",
                "confidence": 0.85,
                "box": [120, 30, 200, 150]
            }
        ],
        "saved_image": "runs/test_road_image.jpg"
    }

    image_record = history_manager.save_record(image_result)

    print("1. Road damage image report saved.")

    # Test video report.
    video_result = {
        "video": TEST_VIDEO,
        "output_video": "runs/test_road_video.mp4",
        "frames_processed": 100,
        "total_detections": 3,
        "frames_with_detections": 2,
        "detection_records": [
            {
                "frame": 10,
                "detections": [
                    {
                        "class": "pothole",
                        "confidence": 0.88,
                        "box": [10, 20, 100, 120]
                    }
                ]
            },
            {
                "frame": 20,
                "detections": [
                    {
                        "class": "pothole",
                        "confidence": 0.82,
                        "box": [30, 40, 130, 140]
                    },
                    {
                        "class": "pothole",
                        "confidence": 0.79,
                        "box": [150, 50, 220, 160]
                    }
                ]
            }
        ]
    }

    video_record = history_manager.save_record(video_result)

    print("2. Road damage video report saved.")

    # Verify SQLite records.
    connection = get_connection()

    try:
        image_row = connection.execute(
            """
            SELECT *
            FROM road_damage_reports
            WHERE image_name = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (TEST_IMAGE,)
        ).fetchone()

        video_row = connection.execute(
            """
            SELECT *
            FROM road_damage_reports
            WHERE video_name = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (TEST_VIDEO,)
        ).fetchone()

        assert image_row is not None
        assert image_row["total_detections"] == 2
        assert image_row["damage_type"] == "pothole"

        assert video_row is not None
        assert video_row["total_detections"] == 3
        assert video_row["video_name"] == TEST_VIDEO

        test_report_ids = [
            image_row["id"],
            video_row["id"]
        ]

        print("3. SQLite image and video verification successful.")

        # Verify Firebase sync queue entries.
        queue_rows = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM sync_queue
            WHERE local_record_id IN (?, ?)
              AND record_type = 'road_damage_report'
            """,
            tuple(test_report_ids)
        ).fetchone()

        assert queue_rows["total"] == 2

        print("4. Firebase sync queue verification successful.")

    finally:
        connection.close()

    # Verify JSON records.
    history = history_manager.get_history()

    assert any(
        item.get("image") == TEST_IMAGE
        for item in history
    )

    assert any(
        item.get("video") == TEST_VIDEO
        for item in history
    )

    print("5. JSON image and video verification successful.")

finally:
    # Remove only the temporary test database records.
    connection = get_connection()

    try:
        for report_id in test_report_ids:
            connection.execute(
                """
                DELETE FROM sync_queue
                WHERE record_type = 'road_damage_report'
                  AND local_record_id = ?
                """,
                (report_id,)
            )

            connection.execute(
                """
                DELETE FROM road_damage_reports
                WHERE id = ?
                """,
                (report_id,)
            )

        connection.commit()

    finally:
        connection.close()

    # Restore original JSON history.
    history_file.write_bytes(original_json)

    print("6. Temporary test data cleaned up.")

print("\nAll road damage history tests passed!")