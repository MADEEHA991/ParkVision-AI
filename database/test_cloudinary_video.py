from pathlib import Path
from backend.cloudinary_manager import upload_video

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VIDEO_PATH = PROJECT_ROOT / "data" / "traffic_videos" / "traffic_test.mp4"


def test_video_upload():
    if not VIDEO_PATH.exists():
        raise FileNotFoundError(f"Video not found: {VIDEO_PATH}")

    print("Uploading ParkVision-AI test video...")

    result = upload_video(VIDEO_PATH)

    print("\nCloudinary video upload successful!")
    print("Public ID:", result["public_id"])
    print("Format:", result["format"])
    print("Video URL:", result["secure_url"])


if __name__ == "__main__":
    try:
        test_video_upload()
    except Exception as error:
        print("\nVideo upload failed:", error)