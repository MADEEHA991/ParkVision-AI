from ultralytics import YOLO

model = YOLO("models/parking_lot.pt")

print("Parking model loaded successfully")
print("Model classes:", model.names)
