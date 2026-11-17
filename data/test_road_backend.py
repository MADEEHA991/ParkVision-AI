from backend.road_damage_detector import RoadDamageDetector

print("Loading Road Damage Model...")

detector = RoadDamageDetector()

print("Model loaded successfully.")

result = detector.detect_image(
    image_path="data/road_test1.jpg",
    save_path="runs/road_damage/backend_test1.jpg"
)

print("\nBACKEND TEST SUCCESSFUL")
print("Total detections:", result["total_detections"])

for detection in result["detections"]:
    print(
        f'{detection["class"]}: '
        f'{detection["confidence"]}'
    )

print("Saved image:", result["saved_image"])