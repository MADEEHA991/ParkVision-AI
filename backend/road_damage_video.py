import cv2
from pathlib import Path
from datetime import datetime

from app_paths import data_path
from backend.road_damage_detector import RoadDamageDetector


class RoadDamageVideoDetector:

    def __init__(self, confidence=0.40, iou=0.50):

        self.detector = RoadDamageDetector(
            confidence=confidence,
            iou=iou
        )

    def detect_video(self, video_path, output_path=None):

        video_path = Path(video_path)

        if not video_path.exists():
            raise FileNotFoundError(
                f"Video not found: {video_path}"
            )

        capture = cv2.VideoCapture(str(video_path))

        if not capture.isOpened():
            raise ValueError("Unable to open video.")

        fps = capture.get(cv2.CAP_PROP_FPS)

        width = int(
            capture.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        height = int(
            capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        if fps <= 0:
            fps = 25.0

        if width <= 0 or height <= 0:
            capture.release()
            raise ValueError("Invalid video dimensions.")

        # Save default output inside writable application data.
        if output_path is None:

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            output_folder = data_path(
                "runs/road_damage"
            )

            output_path = (
                output_folder
                / f"road_video_{timestamp}.mp4"
            )

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        writer = cv2.VideoWriter(
            str(output_path),
            fourcc,
            fps,
            (width, height)
        )

        if not writer.isOpened():
            capture.release()
            raise ValueError(
                "Unable to create output video."
            )

        frame_count = 0
        total_detections = 0
        detection_records = []

        try:

            while True:

                success, frame = capture.read()

                if not success:
                    break

                results = self.detector.model.predict(
                    source=frame,
                    conf=self.detector.confidence,
                    iou=self.detector.iou,
                    verbose=False
                )

                result = results[0]

                annotated_frame = result.plot()

                frame_detections = []

                for box in result.boxes:

                    detection = {
                        "class": self.detector.model.names[
                            int(box.cls)
                        ],

                        "confidence": round(
                            float(box.conf), 3
                        ),

                        "box": [
                            round(float(value), 2)
                            for value in box.xyxy[0]
                        ]
                    }

                    frame_detections.append(
                        detection
                    )

                frame_count += 1

                total_detections += len(
                    frame_detections
                )

                if frame_detections:

                    detection_records.append({
                        "frame": frame_count,
                        "detections": frame_detections
                    })

                writer.write(annotated_frame)

        finally:

            capture.release()
            writer.release()

        return {
            "video": str(video_path),
            "output_video": str(output_path),
            "frames_processed": frame_count,
            "total_detections": total_detections,
            "frames_with_detections": len(
                detection_records
            ),
            "detection_records": detection_records
        }