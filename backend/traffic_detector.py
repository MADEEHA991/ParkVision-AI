import cv2

from backend.parking_detector import ParkingDetector


class TrafficDetector:
    """
    YOLO-based vehicle detection and tracking
    for ParkVision-AI Traffic Monitoring.
    """

    VEHICLE_CLASSES = {
        "car": 2,
        "motorcycle": 3,
        "bus": 5,
        "truck": 7,
    }

    def __init__(self, confidence_threshold=0.40):

        self.detector = ParkingDetector(
            confidence_threshold=confidence_threshold
        )

        self.model = self.detector.model
        self.confidence_threshold = confidence_threshold

        self.reset_counts()

    def reset_counts(self):
        """Reset vehicle counts and tracking history."""

        self.vehicle_counts = {
            "car": 0,
            "bus": 0,
            "truck": 0,
            "motorcycle": 0,
        }

        self.counted_track_ids = set()

        # Reset tracker state for a new video.
        self.model.predictor = None

    def process_frame(self, frame):
        """
        Detect and track vehicles in a video frame.
        Each tracked vehicle is counted only once.
        """

        if frame is None or frame.size == 0:
            raise ValueError("Input video frame is empty.")

        results = self.model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=self.confidence_threshold,
            classes=list(self.VEHICLE_CLASSES.values()),
            verbose=False,
        )

        detections = []

        for result in results:

            if result.boxes is None:
                continue

            boxes = result.boxes

            if boxes.id is None:
                continue

            track_ids = boxes.id.int().cpu().tolist()
            class_ids = boxes.cls.int().cpu().tolist()
            confidences = boxes.conf.cpu().tolist()
            coordinates = boxes.xyxy.int().cpu().tolist()

            for track_id, class_id, confidence, box in zip(
                track_ids,
                class_ids,
                confidences,
                coordinates
            ):

                class_name = self.model.names[class_id]

                if class_name not in self.VEHICLE_CLASSES:
                    continue

                x1, y1, x2, y2 = box

                detections.append({
                    "track_id": int(track_id),
                    "class": class_name,
                    "confidence": float(confidence),
                    "box": (x1, y1, x2, y2),
                })

                # Count each tracked vehicle once.
                if track_id not in self.counted_track_ids:

                    self.counted_track_ids.add(track_id)

                    self.vehicle_counts[class_name] += 1

        annotated_frame = self.draw_detections(
            frame,
            detections
        )

        return {
            "annotated_frame": annotated_frame,
            "detections": detections,
            "vehicle_counts": self.vehicle_counts.copy(),
            "total_vehicles": sum(self.vehicle_counts.values()),
        }

    def draw_detections(self, frame, detections):
        """Draw vehicle boxes, classes and tracking IDs."""

        output = frame.copy()

        for detection in detections:

            x1, y1, x2, y2 = detection["box"]

            label = (
                f"{detection['class']} "
                f"ID:{detection['track_id']} "
                f"{detection['confidence']:.2f}"
            )

            cv2.rectangle(
                output,
                (x1, y1),
                (x2, y2),
                (0, 190, 0),
                2
            )

            cv2.putText(
                output,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 190, 0),
                2,
                cv2.LINE_AA
            )

        return output