import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.road_damage_video import RoadDamageVideoDetector

video_path = PROJECT_ROOT / "data" / "traffic_videos" / "traffic_test.mp4"

if not video_path.exists():
    raise FileNotFoundError(f"Video not found: {video_path}")

detector = RoadDamageVideoDetector(
    confidence=0.40,
    iou=0.50
)

print("Starting road damage video detection...")

results = detector.detect_video(video_path)

print("\nROAD DAMAGE VIDEO RESULTS")
print("-------------------------")
print("Input video:", results["video"])
print("Output video:", results["output_video"])
print("Frames processed:", results["frames_processed"])
print("Total detections:", results["total_detections"])
print("Frames with detections:", results["frames_with_detections"])

print("\nDETECTION DETAILS")

for record in results["detection_records"]:
    print(f"\nFrame {record['frame']}")

    for detection in record["detections"]:
        print(
            detection["class"],
            "Confidence:", detection["confidence"],
            "Box:", detection["box"]
        )

print("\nVideo detection completed successfully!")