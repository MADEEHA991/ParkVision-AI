from pathlib import Path
from ultralytics import YOLO

from app_paths import resource_path


class RoadDamageDetector:

    def __init__(
        self,
        model_path=None,
        confidence=0.40,
        iou=0.50
    ):

        if model_path is None:
            model_path = resource_path(
                Path("models") / "road_damage" / "road_damage.pt"
            )

        self.model_path = Path(model_path)
        self.confidence = confidence
        self.iou = iou

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Road damage model not found: {self.model_path}"
            )

        self.model = YOLO(str(self.model_path))

    def detect_image(self, image_path, save_path=None):

        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        results = self.model.predict(
            source=str(image_path),
            conf=self.confidence,
            iou=self.iou,
            verbose=False
        )

        result = results[0]

        detections = []

        for box in result.boxes:
            detections.append({
                "class": self.model.names[int(box.cls)],
                "confidence": round(float(box.conf), 3),
                "box": [
                    round(float(value), 2)
                    for value in box.xyxy[0]
                ]
            })

        saved_image = None

        if save_path:

            save_path = Path(save_path)

            save_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            result.save(filename=str(save_path))
            saved_image = str(save_path)

        return {
            "image": str(image_path),
            "total_detections": len(detections),
            "detections": detections,
            "saved_image": saved_image
        }