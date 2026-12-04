import os
from pathlib import Path

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

from app_paths import data_path


# ==================================================
# LOAD ENVIRONMENT VARIABLES
# ==================================================

ENV_FILE = data_path(".env")

load_dotenv(ENV_FILE, override=False)


# ==================================================
# CONFIGURE CLOUDINARY
# ==================================================

def configure_cloudinary():
    """Configure Cloudinary using private environment variables."""

    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")

    if not all([cloud_name, api_key, api_secret]):
        raise ValueError(
            "Cloudinary credentials are missing. "
            f"Please check your .env file at: {ENV_FILE}"
        )

    if any(
        value.startswith("your_")
        for value in [cloud_name, api_key, api_secret]
    ):
        raise ValueError(
            "Replace the placeholder credentials in your .env file."
        )

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
        secure=True
    )


# ==================================================
# UPLOAD IMAGE
# ==================================================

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


# ==================================================
# UPLOAD VIDEO
# ==================================================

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