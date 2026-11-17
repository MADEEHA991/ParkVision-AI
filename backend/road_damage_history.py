import json
import uuid
from pathlib import Path
from datetime import datetime

from database.db_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class RoadDamageHistory:

    def __init__(self, history_path="data/road_damage_history.json"):

        self.history_path = Path(history_path)

        if not self.history_path.is_absolute():
            self.history_path = PROJECT_ROOT / self.history_path

        self.history_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.history_path.exists():
            self.history_path.write_text(
                "[]",
                encoding="utf-8"
            )

    def save_record(
        self,
        detection_result,
        cloudinary_image=None,
        cloudinary_video=None
    ):
        """Save image or video damage reports to SQLite and JSON."""

        with open(
            self.history_path,
            "r",
            encoding="utf-8"
        ) as file:
            history = json.load(file)

        if not isinstance(history, list):
            raise ValueError("History file must contain a JSON list.")

        is_video = "video" in detection_result

        timestamp = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        report_uid = uuid.uuid4().hex

        image_path = detection_result.get("image")
        video_path = detection_result.get("video")

        detections = detection_result.get(
            "detections",
            detection_result.get("detection_records", [])
        )

        # Flatten video detections for confidence and damage analysis.
        if is_video:
            flat_detections = [
                detection
                for frame_record in detections
                for detection in frame_record.get("detections", [])
            ]
        else:
            flat_detections = detections

        total_detections = int(
            detection_result.get("total_detections", 0)
        )

        damage_classes = sorted({
            str(item.get("class", "unknown"))
            for item in flat_detections
        })

        damage_type = ", ".join(damage_classes) if damage_classes else "unknown"

        confidences = [
            float(item["confidence"])
            for item in flat_detections
            if "confidence" in item
        ]

        average_confidence = (
            sum(confidences) / len(confidences)
            if confidences else None
        )

        image_upload = cloudinary_image or {}
        video_upload = cloudinary_video or {}

        # Preserve the existing image JSON record structure.
        if is_video:
            record = {
                "timestamp": timestamp,
                "video": video_path,
                "output_video": detection_result.get("output_video"),
                "frames_processed": detection_result.get(
                    "frames_processed", 0
                ),
                "total_detections": total_detections,
                "frames_with_detections": detection_result.get(
                    "frames_with_detections", 0
                ),
                "detection_records": detections
            }
        else:
            record = {
                "timestamp": timestamp,
                "image": image_path,
                "total_detections": total_detections,
                "detections": detections,
                "saved_image": detection_result.get("saved_image")
            }

        connection = get_connection()

        try:
            cursor = connection.execute(
                """
                INSERT INTO road_damage_reports (
                    report_uid,
                    reported_at,
                    image_name,
                    video_name,
                    damage_type,
                    total_detections,
                    detections_json,
                    confidence,
                    local_image_path,
                    local_video_path,
                    cloudinary_image_public_id,
                    cloudinary_image_url,
                    cloudinary_video_public_id,
                    cloudinary_video_url,
                    sync_status,
                    report_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    report_uid,
                    timestamp,
                    Path(image_path).name if image_path else None,
                    Path(video_path).name if video_path else None,
                    damage_type,
                    total_detections,
                    json.dumps(detections),
                    average_confidence,
                    str(image_path) if image_path else None,
                    str(video_path) if video_path else None,
                    image_upload.get("public_id"),
                    image_upload.get("secure_url"),
                    video_upload.get("public_id"),
                    video_upload.get("secure_url"),
                    "pending",
                    "reported"
                )
            )

            report_id = cursor.lastrowid

            # Add the report to the future Firebase sync queue.
            connection.execute(
                """
                INSERT INTO sync_queue (
                    record_type,
                    local_record_id,
                    operation,
                    sync_status,
                    retry_count,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    "road_damage_report",
                    report_id,
                    "create",
                    "pending",
                    0,
                    timestamp
                )
            )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        # Append to existing JSON history.
        history.append(record)

        with open(
            self.history_path,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(history, file, indent=4)

        return record

    def get_history(self):
        """Return previously saved JSON road damage records."""

        with open(
            self.history_path,
            "r",
            encoding="utf-8"
        ) as file:
            history = json.load(file)

        if not isinstance(history, list):
            raise ValueError("History file must contain a JSON list.")

        return history