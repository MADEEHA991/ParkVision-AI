from pathlib import Path

import cv2
from ultralytics import YOLO


PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_DIR / "models" / "parking_lot.pt"


class ParkingModel:

    def __init__(self, confidence=0.25):

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Parking model not found: {MODEL_PATH}"
            )

        self.model = YOLO(str(MODEL_PATH))
        self.confidence = confidence

    def detect(self, image):

        if image is None or image.size == 0:
            raise ValueError("Invalid input image.")

        results = self.model.predict(
            source=image,
            conf=self.confidence,
            imgsz=640,
            verbose=False
        )

        result = results[0]

        occupied = 0
        available = 0

        annotated_image = image.copy()

        for box in result.boxes:

            class_id = int(box.cls[0])
            class_name = self.model.names[class_id]

            x1, y1, x2, y2 = map(
                int, box.xyxy[0].tolist()
            )

            if class_name == "space-occupied":
                occupied += 1
                color = (0, 0, 220)       # Red

            elif class_name == "space-empty":
                available += 1
                color = (0, 190, 0)       # Green

            else:
                continue

            # Draw bounding box only: no labels or confidence scores
            cv2.rectangle(
                annotated_image,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

        total = occupied + available

        percentage = (
            occupied / total * 100
            if total > 0 else 0
        )

        return {
            "total": total,
            "occupied": occupied,
            "available": available,
            "occupancy_percentage": round(percentage, 2),
            "annotated_image": annotated_image
        }