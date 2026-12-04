from pathlib import Path

import cv2
from ultralytics import YOLO

from app_paths import resource_path


class ParkingDetector:
    """YOLO-based vehicle detection for ParkVision AI."""

    VEHICLE_CLASSES = {
        "car",
        "truck",
        "bus",
        "motorcycle",
    }

    def __init__(
        self,
        model_path=None,
        confidence_threshold=0.40,
    ):
        # Resolve the model path for development and packaged EXE.
        if model_path is None:
            model_path = resource_path(
                Path("models") / "yolo11n.pt"
            )
        else:
            model_path = Path(model_path)

            if not model_path.is_absolute():
                model_path = resource_path(model_path)

        if not model_path.exists():
            raise FileNotFoundError(
                f"YOLO model not found: {model_path}"
            )

        self.model = YOLO(str(model_path))
        self.confidence_threshold = confidence_threshold

    def detect(self, frame):
        """Detect vehicles in an image or video frame."""

        if frame is None or frame.size == 0:
            raise ValueError("Input image or frame is empty.")

        results = self.model(frame, verbose=False)
        detections = []

        for result in results:
            if result.boxes is None:
                continue

            for box in result.boxes:
                confidence = float(box.conf[0])

                if confidence < self.confidence_threshold:
                    continue

                class_id = int(box.cls[0])
                class_name = self.model.names[class_id]

                if class_name not in self.VEHICLE_CLASSES:
                    continue

                x1, y1, x2, y2 = box.xyxy[0].tolist()

                detections.append({
                    "class": class_name,
                    "confidence": confidence,
                    "box": (
                        int(x1),
                        int(y1),
                        int(x2),
                        int(y2),
                    ),
                })

        return detections

    def draw_detections(self, frame, detections):
        """Draw detected vehicles and confidence scores."""

        output = frame.copy()

        for detection in detections:
            x1, y1, x2, y2 = detection["box"]

            label = (
                f"{detection['class']} "
                f"{detection['confidence']:.2f}"
            )

            cv2.rectangle(
                output,
                (x1, y1),
                (x2, y2),
                (0, 190, 0),
                2,
            )

            cv2.putText(
                output,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 190, 0),
                2,
                cv2.LINE_AA,
            )

        return output