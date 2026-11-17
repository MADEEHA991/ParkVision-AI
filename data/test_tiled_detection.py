import cv2
from ultralytics import YOLO

image = cv2.imread("data/parking_lot.jpg")

if image is None:
    raise FileNotFoundError("Parking image not found")

model = YOLO("models/yolo11n.pt")

height, width = image.shape[:2]

tiles = [
    image[0:height//2, 0:width//2],
    image[0:height//2, width//2:width],
    image[height//2:height, 0:width//2],
    image[height//2:height, width//2:width],
]

detections = []

for tile in tiles:
    enlarged = cv2.resize(tile, None, fx=2, fy=2)

    results = model(
        enlarged,
        imgsz=960,
        conf=0.05,
        classes=[2, 3, 5, 7],
        verbose=False
    )

    for result in results:
        for box in result.boxes:
            class_name = model.names[int(box.cls[0])]
            confidence = float(box.conf[0])

            detections.append({
                "vehicle": class_name,
                "confidence": round(confidence, 2)
            })

print("Vehicles detected:", len(detections))
print("Detection details:")

for detection in detections:
    print(detection)
