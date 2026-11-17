from pathlib import Path
from backend.cloudinary_manager import upload_image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
IMAGE_PATH = PROJECT_ROOT / "data" / "road_test1.jpg"


def test_image_upload():
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

    print("Uploading road-damage test image...")

    result = upload_image(IMAGE_PATH)

    print("\nCloudinary image upload successful!")
    print("Public ID:", result["public_id"])
    print("Format:", result["format"])
    print("Image URL:", result["secure_url"])


if __name__ == "__main__":
    try:
        test_image_upload()
    except Exception as error:
        print("\nUpload failed:", error)