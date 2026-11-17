import json

from database.db_connection import get_connection
from database.firebase_connection import connect_firebase


def sync_pending_reports(limit=50):
    """Synchronize pending road damage reports to Firebase Firestore."""

    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    db = connect_firebase()
    connection = get_connection()

    results = {
        "total": 0,
        "synced": 0,
        "failed": 0
    }

    try:
        reports = connection.execute(
            """
            SELECT
                sq.id AS queue_id,
                sq.retry_count,
                r.id AS report_id,
                r.report_uid,
                r.reported_at,
                r.image_name,
                r.video_name,
                r.damage_type,
                r.total_detections,
                r.detections_json,
                r.confidence,
                r.cloudinary_image_public_id,
                r.cloudinary_image_url,
                r.cloudinary_video_public_id,
                r.cloudinary_video_url,
                r.report_status
            FROM sync_queue AS sq
            INNER JOIN road_damage_reports AS r
                ON r.id = sq.local_record_id
            WHERE sq.record_type = ?
                AND sq.sync_status IN ('pending', 'failed')
            ORDER BY sq.created_at ASC
            LIMIT ?
            """,
            ("road_damage_report", limit)
        ).fetchall()

        results["total"] = len(reports)

        for report in reports:
            try:
                report_uid = report["report_uid"]

                if not report_uid:
                    raise ValueError("Report UID is missing.")

                detections = json.loads(
                    report["detections_json"] or "[]"
                )

                firebase_data = {
                    "report_uid": report_uid,
                    "reported_at": report["reported_at"],
                    "image_name": report["image_name"],
                    "video_name": report["video_name"],
                    "damage_type": report["damage_type"],
                    "total_detections": report["total_detections"],
                    "detections": detections,
                    "confidence": report["confidence"],
                    "cloudinary_image_public_id":
                        report["cloudinary_image_public_id"],
                    "cloudinary_image_url":
                        report["cloudinary_image_url"],
                    "cloudinary_video_public_id":
                        report["cloudinary_video_public_id"],
                    "cloudinary_video_url":
                        report["cloudinary_video_url"],
                    "report_status": report["report_status"],
                    "sync_status": "synced",
                    "source": "ParkVision-AI"
                }

                # Use report_uid as a stable document ID.
                # Retrying a report updates the same document.
                document = (
                    db.collection("road_damage_reports")
                    .document(report_uid)
                )

                document.set(firebase_data, merge=True)

                # Update local database after Firestore succeeds.
                with connection:
                    connection.execute(
                        """
                        UPDATE road_damage_reports
                        SET firebase_document_id = ?,
                            sync_status = 'synced'
                        WHERE id = ?
                        """,
                        (document.id, report["report_id"])
                    )

                    connection.execute(
                        """
                        UPDATE sync_queue
                        SET sync_status = 'synced',
                            last_error = NULL,
                            synced_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                        """,
                        (report["queue_id"],)
                    )

                results["synced"] += 1
                print(
                    f"Report synchronized: {report_uid}"
                )

            except Exception as error:
                error_message = (
                    f"{type(error).__name__}: {error}"
                )[:1000]

                with connection:
                    connection.execute(
                        """
                        UPDATE sync_queue
                        SET sync_status = 'failed',
                            retry_count = retry_count + 1,
                            last_error = ?
                        WHERE id = ?
                        """,
                        (error_message, report["queue_id"])
                    )

                    connection.execute(
                        """
                        UPDATE road_damage_reports
                        SET sync_status = 'failed'
                        WHERE id = ?
                        """,
                        (report["report_id"],)
                    )

                results["failed"] += 1
                print(
                    f"Report synchronization failed: "
                    f"{report['report_uid']}"
                )
                print(f"Reason: {error_message}")

        return results

    finally:
        connection.close()


if __name__ == "__main__":
    try:
        summary = sync_pending_reports()

        print("\nFirebase Synchronization Summary")
        print("--------------------------------")
        print(f"Total reports: {summary['total']}")
        print(f"Successfully synced: {summary['synced']}")
        print(f"Failed: {summary['failed']}")

    except Exception as error:
        print("Firebase synchronization could not start.")
        print(f"Error: {error}")