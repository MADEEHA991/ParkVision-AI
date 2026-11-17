import json
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent

PARKING_SPACES_FILE = (
    PROJECT_DIR / "data" / "parking_spaces.json"
)


def load_parking_spaces(file_path=None):
    """Load and validate calibrated parking-space rectangles."""

    path = Path(file_path) if file_path else PARKING_SPACES_FILE

    if not path.exists():
        raise FileNotFoundError(
            f"Parking calibration file not found: {path}"
        )

    with open(path, "r", encoding="utf-8") as file:
        raw_spaces = json.load(file)

    if not isinstance(raw_spaces, list):
        raise ValueError("Parking-space data must be a JSON list.")

    spaces = []

    for index, rectangle in enumerate(raw_spaces, start=1):

        if not isinstance(rectangle, (list, tuple)) or len(rectangle) != 4:
            raise ValueError(
                f"Space {index} must contain four coordinates."
            )

        x1, y1, x2, y2 = map(int, rectangle)

        if x1 < 0 or y1 < 0 or x2 <= x1 or y2 <= y1:
            raise ValueError(
                f"Invalid rectangle for space {index}: {rectangle}"
            )

        spaces.append((x1, y1, x2, y2))

    return spaces


def calculate_overlap_ratio(space_box, vehicle_box):
    """Calculate the fraction of a parking space covered by a vehicle."""

    sx1, sy1, sx2, sy2 = space_box
    vx1, vy1, vx2, vy2 = vehicle_box

    ix1 = max(sx1, vx1)
    iy1 = max(sy1, vy1)
    ix2 = min(sx2, vx2)
    iy2 = min(sy2, vy2)

    intersection = (
        max(0, ix2 - ix1) *
        max(0, iy2 - iy1)
    )

    space_area = (sx2 - sx1) * (sy2 - sy1)

    if space_area <= 0:
        return 0.0

    return intersection / space_area


def check_parking_spaces(
    detections,
    occupancy_threshold=0.20,
    file_path=None,
):
    """
    Determine whether calibrated parking spaces are occupied.

    Returns one result per parking space.
    """

    if not 0 <= occupancy_threshold <= 1:
        raise ValueError(
            "Occupancy threshold must be between 0 and 1."
        )

    parking_spaces = load_parking_spaces(file_path)
    results = []

    for index, space in enumerate(parking_spaces, start=1):

        best_score = 0.0
        matched_vehicle = None

        for detection in detections:

            vehicle_box = detection.get("box")

            if not vehicle_box or len(vehicle_box) != 4:
                continue

            score = calculate_overlap_ratio(
                space,
                vehicle_box,
            )

            if score > best_score:
                best_score = score
                matched_vehicle = detection

        occupied = best_score >= occupancy_threshold

        results.append({
            "space": index,
            "occupied": occupied,
            "box": space,
            "matched_vehicle": matched_vehicle if occupied else None,
            "score": best_score,
        })

    return results