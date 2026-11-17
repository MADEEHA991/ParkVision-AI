from backend.road_damage_detector import RoadDamageDetector
from backend.road_damage_history import RoadDamageHistory

print("Loading Road Damage Detector...")

detector = RoadDamageDetector()
history = RoadDamageHistory()

print("Running pothole detection...")

result = detector.detect_image(
    image_path="data/road_test1.jpg",
    save_path="runs/road_damage/history_test1.jpg"
)

print("Saving detection history...")

record = history.save_record(result)

print("\nROAD DAMAGE HISTORY TEST SUCCESSFUL")
print("Image:", record["image"])
print("Total detections:", record["total_detections"])
print("History records:", len(history.get_history()))
print("Saved result:", record["saved_image"])