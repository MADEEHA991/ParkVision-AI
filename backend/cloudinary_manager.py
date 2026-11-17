import os
from pathlib import Path

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv


# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")


def configure_cloudinary():
    """Configure Cloudinary using private environment variables."""

    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")

    if not all([cloud_name, api_key, api_secret]):
        raise ValueError(
            "Cloudinary credentials are missing. Check your .env file."
        )

    if any(value.startswith("your_") for value in
           [cloud_name, api_key, api_secret]):
        raise ValueError("Replace the placeholder credentials in .env.")

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
        secure=True
    )


def upload_image(file_path, folder="parkvision/road_reports"):
    """Upload an image to Cloudinary."""

    configure_cloudinary()

    result = cloudinary.uploader.upload(
        str(file_path),
        folder=folder,
        resource_type="image"
    )

    return {
        "public_id": result["public_id"],
        "secure_url": result["secure_url"],
        "format": result.get("format")
    }


def upload_video(file_path, folder="parkvision/road_videos"):
    """Upload a video to Cloudinary."""

    configure_cloudinary()

    result = cloudinary.uploader.upload(
        str(file_path),
        folder=folder,
        resource_type="video"
    )

    return {
        "public_id": result["public_id"],
        "secure_url": result["secure_url"],
        "format": result.get("format")
    }