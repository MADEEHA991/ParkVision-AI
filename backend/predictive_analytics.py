import json
from pathlib import Path
from datetime import datetime
from statistics import mean

from app_paths import seed_user_file


def load_json_history(filename):
    """Load a JSON history file safely."""

    file_path = seed_user_file(
        Path("data") / filename
    )

    if not file_path.exists():
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def parse_timestamp(record, fields):
    """Read the first valid timestamp field from a record."""

    for field in fields:
        value = record.get(field)

        if not value:
            continue

        try:
            return datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )
        except (ValueError, TypeError):
            continue

    return None


def get_parking_analytics():

    records = load_json_history("parking_history.json")

    valid_records = []

    for record in records:
        try:
            occupied = float(record.get("occupied", 0))
            available = float(record.get("available", 0))
            total = float(record.get("total", occupied + available))

            if total <= 0:
                continue

            percentage = float(
                record.get(
                    "occupancy_percentage",
                    occupied / total * 100
                )
            )

            valid_records.append({
                "date": parse_timestamp(record, ["date_time"]),
                "total": total,
                "occupied": occupied,
                "available": available,
                "occupancy": percentage
            })

        except (ValueError, TypeError):
            continue

    valid_records.sort(
        key=lambda item: item["date"] or datetime.min
    )

    if not valid_records:
        return {
            "record_count": 0,
            "average_occupancy": 0,
            "latest_occupancy": 0,
            "average_available": 0,
            "minimum_occupancy": 0,
            "maximum_occupancy": 0,
            "change": 0,
            "trend": "No data",
            "baseline_occupancy": None,
            "forecast_status": "Insufficient data",
            "records": []
        }

    occupancies = [r["occupancy"] for r in valid_records]
    available_values = [r["available"] for r in valid_records]

    latest = valid_records[-1]

    recent = occupancies[-5:]

    if len(occupancies) >= 10:
        previous = occupancies[-10:-5]
        change = round(mean(recent) - mean(previous), 2)
    else:
        change = None

    if change is None:
        trend = "Not enough observations for comparison"
    elif change > 1:
        trend = "Increasing"
    elif change < -1:
        trend = "Decreasing"
    else:
        trend = "Stable"

    baseline = round(mean(recent), 2)

    return {
        "record_count": len(valid_records),
        "average_occupancy": round(mean(occupancies), 2),
        "latest_occupancy": round(latest["occupancy"], 2),
        "average_available": round(mean(available_values), 2),
        "minimum_occupancy": round(min(occupancies), 2),
        "maximum_occupancy": round(max(occupancies), 2),
        "change": change,
        "trend": trend,
        "baseline_occupancy": baseline,
        "forecast_status": "Historical baseline only",
        "latest_date": (
            latest["date"].isoformat()
            if latest["date"] else "Unknown"
        ),
        "records": valid_records
    }


def get_traffic_analytics():

    records = load_json_history("traffic_history.json")

    total_vehicles = 0
    vehicle_counts = {}
    congestion_counts = {}
    density_counts = []

    for record in records:
        try:
            total_vehicles += int(record.get("total_vehicles", 0))

            counts = record.get("vehicle_counts", {})

            if isinstance(counts, dict):
                for vehicle, count in counts.items():
                    vehicle_counts[vehicle] = (
                        vehicle_counts.get(vehicle, 0) + int(count)
                    )

            congestion = str(
                record.get("congestion", "Unknown")
            )

            congestion_counts[congestion] = (
                congestion_counts.get(congestion, 0) + 1
            )

            density_counts.append(
                str(record.get("density", "Unknown"))
            )

        except (ValueError, TypeError):
            continue

    return {
        "record_count": len(records),
        "total_vehicles": total_vehicles,
        "vehicle_counts": vehicle_counts,
        "congestion_counts": congestion_counts,
        "latest_congestion": (
            records[-1].get("congestion", "Unknown")
            if records else "No data"
        ),
        "latest_density": (
            records[-1].get("density", "Unknown")
            if records else "No data"
        ),
        "forecast_status": (
            "Insufficient historical data for forecasting"
            if len(records) < 10
            else "Historical data available; validation required"
        )
    }


def get_road_damage_analytics():

    records = load_json_history("road_damage_history.json")

    total_detections = 0
    damage_types = {}
    confidence_values = []

    for record in records:

        detections = record.get(
            "detections",
            record.get("detection_records", [])
        )

        if not isinstance(detections, list):
            continue

        # Video records contain detections grouped by frame.
        if detections and isinstance(detections[0], dict):
            if "detections" in detections[0]:
                detections = [
                    detection
                    for frame in detections
                    for detection in frame.get("detections", [])
                ]

        total_detections += len(detections)

        for detection in detections:

            if not isinstance(detection, dict):
                continue

            damage_type = str(
                detection.get("class", "Unknown")
            )

            damage_types[damage_type] = (
                damage_types.get(damage_type, 0) + 1
            )

            try:
                confidence_values.append(
                    float(detection.get("confidence", 0))
                )
            except (ValueError, TypeError):
                pass

    average_confidence = (
        round(mean(confidence_values) * 100, 2)
        if confidence_values else 0
    )

    return {
        "record_count": len(records),
        "total_detections": total_detections,
        "damage_types": damage_types,
        "average_confidence": average_confidence
    }


def get_all_analytics():
    """Return all analytics for the desktop application."""

    parking = get_parking_analytics()
    traffic = get_traffic_analytics()
    road = get_road_damage_analytics()

    return {
        "parking": parking,
        "traffic": traffic,
        "road_damage": road,
        "summary": {
            "parking_records": parking["record_count"],
            "traffic_records": traffic["record_count"],
            "road_damage_records": road["record_count"]
        }
    }
