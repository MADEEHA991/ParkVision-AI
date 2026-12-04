import os
import sys
import shutil
from pathlib import Path

# Project folder during development; bundled folder when packaged
if getattr(sys, "frozen", False):
    RESOURCE_DIR = Path(sys._MEIPASS)
    APP_DATA_DIR = (
        Path(os.environ.get("LOCALAPPDATA", Path.home()))
        / "ParkVision-AI"
    )
else:
    RESOURCE_DIR = Path(__file__).resolve().parent
    APP_DATA_DIR = RESOURCE_DIR


def resource_path(relative_path):
    """Find a read-only file bundled with the application."""
    return RESOURCE_DIR / relative_path


def data_path(relative_path):
    """Get a writable application-data path."""
    path = APP_DATA_DIR / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def seed_user_file(relative_path):
    """Copy bundled initial data only when no user copy exists."""
    source = resource_path(relative_path)
    destination = data_path(relative_path)

    if not destination.exists() and source.exists():
        shutil.copy2(source, destination)

    return destination
