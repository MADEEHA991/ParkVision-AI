import cv2
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.traffic_detector import TrafficDetector

VIDEO_PATH = Path("data/traffic_videos/traffic_test.mp4")
OUTPUT_PATH = Path("data/traffic_videos/traffic_detected.mp4")


def main():
    if not VIDEO_PATH.exists():
        raise FileNotFoundError(f"Video not found: {VIDEO_PATH}")

    detector = TrafficDetector(confidence_threshold=0.40)

    cap = cv2.VideoCapture(str(VIDEO_PATH))

    if not cap.isOpened():
        raise RuntimeError("Could not open traffic video.")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0 or width <= 0 or height <= 0:
        cap.release()
        raise RuntimeError("Invalid video properties.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    writer = cv2.VideoWriter(
        str(OUTPUT_PATH),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not create output video.")

    frame_number = 0
    latest_counts = {}

    print("Starting traffic detection...")

    try:
        while True:
            success, frame = cap.read()

            if not success:
                break

            result = detector.process_frame(frame)

            writer.write(result["annotated_frame"])

            latest_counts = result["vehicle_counts"]
            frame_number += 1

            if frame_number % 50 == 0:
                print(f"Processed {frame_number}/{total_frames} frames")

    finally:
        cap.release()
        writer.release()

    print("\nTRAFFIC DETECTION RESULTS")
    print("-------------------------")

    for vehicle, count in latest_counts.items():
        print(f"{vehicle.capitalize()}: {count}")

    print(f"Total unique vehicles: {sum(latest_counts.values())}")
    print(f"Frames processed: {frame_number}")
    print(f"Output video: {OUTPUT_PATH.resolve()}")


if __name__ == "__main__":
    main()