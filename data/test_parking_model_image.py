import cv2
from ultralytics import YOLO

model = YOLO("models/parking_lot.pt")
image = cv2.imread("data/parking_lot.jpg")

if image is None:
    raise FileNotFoundError("Parking image not found")

results = model.predict(
    source=image,
    conf=0.25,
    imgsz=640,
    verbose=False
)

result = results[0]
annotated = result.plot()

cv2.imwrite("data/parking_model_result.jpg", annotated)

print("Parking image tested successfully")
print("Total parking spaces detected:", len(result.boxes))

for box in result.boxes:
    class_id = int(box.cls[0])
    confidence = float(box.conf[0])

    print(
        model.names[class_id],
        "Confidence:",
        round(confidence, 3)
    )

print("Result saved: data/parking_model_result.jpg")
