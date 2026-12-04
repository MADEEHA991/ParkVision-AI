import json
import re
from pathlib import Path

from database.db_connection import get_connection
from backend.road_repair_manager import RoadRepairManager
from app_paths import seed_user_file


class ParkVisionAssistant:

    def __init__(self):
        self.repair_manager = RoadRepairManager()

    # ==================================================
    # LOAD JSON DATA
    # ==================================================

    def load_json(self, filename):
        file_path = seed_user_file(Path("data") / filename)

        try:
            if not file_path.exists():
                return []

            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, list):
                return data

            if isinstance(data, dict):
                for key in ("records", "history", "data"):
                    if isinstance(data.get(key), list):
                        return data[key]

            return []

        except (json.JSONDecodeError, OSError) as error:
            print(f"Could not load {filename}: {error}")
            return []

    # ==================================================
    # GET PROJECT DATA
    # ==================================================

    def get_parking_data(self):
        return self.load_json("parking_history.json")

    def get_traffic_data(self):
        return self.load_json("traffic_history.json")

    def get_road_data(self):
        return self.load_json("road_damage_history.json")

    # ==================================================
    # DATABASE COUNTS
    # ==================================================

    def get_database_counts(self):
        tables = [
            "parking_records",
            "traffic_records",
            "road_damage_reports",
            "repair_assignments",
            "repair_evidence"
        ]

        counts = {}
        connection = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                counts[table] = cursor.fetchone()[0]

        except Exception as error:
            print(f"Database count error: {error}")

            for table in tables:
                counts.setdefault(table, 0)

        finally:
            if connection:
                connection.close()

        return counts

    # ==================================================
    # HELPER FUNCTIONS
    # ==================================================

    @staticmethod
    def get_value(record, *keys, default=0):
        for key in keys:
            value = record.get(key)

            if value is not None:
                return value

        return default

    @staticmethod
    def to_number(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def format_number(value):
        number = ParkVisionAssistant.to_number(value)

        if number.is_integer():
            return str(int(number))

        return str(round(number, 2))

    @staticmethod
    def get_words(question):
        return set(re.findall(r"\b[a-z]+\b", question.lower()))

    # ==================================================
    # PARKING ANSWERS
    # ==================================================

    def parking_answer(self, question):
        records = self.get_parking_data()

        if not records:
            return "No parking history records are currently available."

        latest = records[-1]

        total = self.get_value(
            latest, "total_spaces", "total", default=0
        )

        occupied = self.get_value(
            latest, "occupied_spaces", "occupied", default=0
        )

        available = self.get_value(
            latest, "available_spaces", "available", default=0
        )

        percentage = self.get_value(
            latest,
            "occupancy_percentage",
            "occupancy",
            default=0
        )

        if not percentage and self.to_number(total) > 0:
            percentage = (
                self.to_number(occupied)
                / self.to_number(total)
            ) * 100

        percentages = []

        for record in records:
            value = self.get_value(
                record,
                "occupancy_percentage",
                "occupancy",
                default=None
            )

            if value is not None:
                percentages.append(self.to_number(value))

        average_occupancy = (
            sum(percentages) / len(percentages)
            if percentages else 0
        )

        words = self.get_words(question)

        if "average" in words:
            return (
                f"Average parking occupancy: {average_occupancy:.2f}%\n"
                f"Total parking records: {len(records)}"
            )

        if words.intersection({"available", "vacant", "free"}):
            return (
                f"Available parking spaces: {available}\n"
                f"Total parking spaces: {total}\n"
                f"Occupied spaces: {occupied}"
            )

        if words.intersection({"occupied", "occupancy"}):
            return (
                f"Occupied parking spaces: {occupied}\n"
                f"Occupancy percentage: "
                f"{self.to_number(percentage):.2f}%\n"
                f"Total parking spaces: {total}"
            )

        recorded_at = self.get_value(
            latest,
            "recorded_at",
            "date_time",
            default="Not available"
        )

        return (
            "Latest Parking Information\n"
            f"Total spaces: {total}\n"
            f"Occupied spaces: {occupied}\n"
            f"Available spaces: {available}\n"
            f"Occupancy: {self.to_number(percentage):.2f}%\n"
            f"Recorded at: {recorded_at}"
        )

    # ==================================================
    # TRAFFIC ANSWERS
    # ==================================================

    def traffic_answer(self, question):
        records = self.get_traffic_data()

        if not records:
            return "No traffic monitoring records are currently available."

        total_vehicles = 0
        total_cars = 0
        total_buses = 0
        total_trucks = 0
        total_motorcycles = 0

        for record in records:

            vehicle_counts = record.get("vehicle_counts", {})

            if not isinstance(vehicle_counts, dict):
                vehicle_counts = {}

            total_vehicles += self.to_number(
                record.get("total_vehicles", 0)
            )

            total_cars += self.to_number(
                vehicle_counts.get(
                    "car", record.get("car_count", 0)
                )
            )

            total_buses += self.to_number(
                vehicle_counts.get(
                    "bus", record.get("bus_count", 0)
                )
            )

            total_trucks += self.to_number(
                vehicle_counts.get(
                    "truck", record.get("truck_count", 0)
                )
            )

            total_motorcycles += self.to_number(
                vehicle_counts.get(
                    "motorcycle", record.get("motorcycle_count", 0)
                )
            )

        latest = records[-1]

        congestion = latest.get("congestion", "Not available")
        density = latest.get("density", "Not available")

        words = self.get_words(question)

        if words.intersection({"car", "cars"}):
            return f"Total cars detected: {self.format_number(total_cars)}"

        if words.intersection({"bus", "buses"}):
            return f"Total buses detected: {self.format_number(total_buses)}"

        if words.intersection({"truck", "trucks"}):
            return f"Total trucks detected: {self.format_number(total_trucks)}"

        if words.intersection({"motorcycle", "motorcycles", "bike", "bikes"}):
            return (
                "Total motorcycles detected: "
                f"{self.format_number(total_motorcycles)}"
            )

        if words.intersection({"congestion", "density"}):
            return (
                f"Latest traffic congestion: {congestion}\n"
                f"Traffic density: {density}"
            )

        return (
            "Traffic Monitoring Summary\n"
            f"Traffic recordings: {len(records)}\n"
            f"Total vehicles detected: {self.format_number(total_vehicles)}\n"
            f"Cars: {self.format_number(total_cars)}\n"
            f"Buses: {self.format_number(total_buses)}\n"
            f"Trucks: {self.format_number(total_trucks)}\n"
            f"Motorcycles: {self.format_number(total_motorcycles)}\n"
            f"Latest congestion: {congestion}\n"
            f"Latest density: {density}"
        )

    # ==================================================
    # ROAD DAMAGE ANSWERS
    # ==================================================

    def road_answer(self, question):
        records = self.get_road_data()

        if not records:
            return "No road damage detection records are currently available."

        total_detections = 0
        potholes = 0
        cracks = 0
        alligator = 0

        def parse_detections(value):
            if isinstance(value, str):
                try:
                    value = json.loads(value)
                except json.JSONDecodeError:
                    return []
            return value if isinstance(value, list) else []

        def count_detection(detection):
            nonlocal total_detections, potholes, cracks, alligator

            if not isinstance(detection, dict):
                return

            total_detections += 1

            label = str(
                detection.get(
                    "class",
                    detection.get(
                        "class_name",
                        detection.get("damage_type", "")
                    )
                )
            ).lower()

            if "alligator" in label:
                alligator += 1
            elif "pothole" in label:
                potholes += 1
            elif "crack" in label:
                cracks += 1

        for record in records:
            if not isinstance(record, dict):
                continue

            # Video records contain detections inside individual frames.
            video_records = parse_detections(
                record.get("detection_records", [])
            )

            if video_records:
                for frame_record in video_records:
                    if not isinstance(frame_record, dict):
                        continue

                    frame_detections = parse_detections(
                        frame_record.get(
                            "detections",
                            frame_record.get("detections_json", [])
                        )
                    )

                    for detection in frame_detections:
                        count_detection(detection)

                continue

            # Image records contain detections directly.
            detections = parse_detections(
                record.get(
                    "detections",
                    record.get("detections_json", [])
                )
            )

            if detections:
                for detection in detections:
                    count_detection(detection)
            else:
                # Fallback for older summary-only records.
                count = self.to_number(
                    record.get("total_detections", 0)
                )

                total_detections += count

                damage_type = str(
                    record.get("damage_type", "")
                ).lower()

                if "alligator" in damage_type:
                    alligator += count
                elif "pothole" in damage_type:
                    potholes += count
                elif "crack" in damage_type:
                    cracks += count

        words = self.get_words(question)

        if words.intersection({"alligator"}):
            return (
                f"Alligator damage detections: {self.format_number(alligator)}\n"
                f"Road damage records: {len(records)}"
            )

        if words.intersection({"pothole", "potholes"}):
            return (
                f"Pothole detections: {self.format_number(potholes)}\n"
                f"Road damage records: {len(records)}"
            )

        if words.intersection({"crack", "cracks"}):
            return (
                f"Crack detections: {self.format_number(cracks)}\n"
                f"Alligator damage detections: {self.format_number(alligator)}\n"
                f"Road damage records: {len(records)}"
            )

        return (
            "Road Damage Detection Summary\n"
            f"Road damage records: {len(records)}\n"
            f"Total detections: {self.format_number(total_detections)}\n"
            f"Pothole detections: {self.format_number(potholes)}\n"
            f"Crack detections: {self.format_number(cracks)}\n"
            f"Alligator damage detections: {self.format_number(alligator)}"
        )
    def repair_answer(self):
        try:
            summary = self.repair_manager.get_summary()
            reports = self.repair_manager.get_reports()

            result = [
                "Road Repair Tracking Summary",
                f"Total reports: {summary.get('total_reports', 0)}",
                f"Reported: {summary.get('reported', 0)}",
                f"Assigned: {summary.get('assigned', 0)}",
                f"Pending: {summary.get('pending', 0)}",
                f"In progress: {summary.get('in_progress', 0)}",
                f"Completed: {summary.get('completed', 0)}",
                f"Verified: {summary.get('verified', 0)}",
                "",
                "Recent Repair Reports:"
            ]

            for report in reports[:5]:

                report_id = self.get_value(
                    report, "report_id", "id", default="N/A"
                )

                damage_type = self.get_value(
                    report, "damage_type", default="Unknown"
                )

                team = self.get_value(
                    report, "assigned_team", default="Not assigned"
                )

                status = self.get_value(
                    report, "repair_status", default="Not assigned"
                )

                result.append(
                    f"Report {report_id}: {damage_type} | "
                    f"Team: {team} | Status: {status}"
                )

            return "\n".join(result)

        except Exception as error:
            return f"Unable to retrieve repair information: {error}"

    # ==================================================
    # PROJECT OVERVIEW
    # ==================================================

    def overview_answer(self):
        parking = self.get_parking_data()
        traffic = self.get_traffic_data()
        road = self.get_road_data()

        database_counts = self.get_database_counts()

        total_vehicles = sum(
            self.to_number(record.get("total_vehicles", 0))
            for record in traffic
        )

        total_road_detections = sum(
            self.to_number(record.get("total_detections", 0))
            for record in road
        )

        return (
            "ParkVision-AI Project Overview\n"
            "\n"
            "PARKING MONITORING\n"
            f"Parking history records: {len(parking)}\n"
            "\n"
            "TRAFFIC MONITORING\n"
            f"Traffic recordings: {len(traffic)}\n"
            f"Vehicles detected: {self.format_number(total_vehicles)}\n"
            "\n"
            "ROAD DAMAGE DETECTION\n"
            f"Road damage records: {len(road)}\n"
            f"Total recorded detections: "
            f"{self.format_number(total_road_detections)}\n"
            "\n"
            "DATABASE INFORMATION\n"
            f"Parking database records: "
            f"{database_counts['parking_records']}\n"
            f"Traffic database records: "
            f"{database_counts['traffic_records']}\n"
            f"Road damage database records: "
            f"{database_counts['road_damage_reports']}\n"
            f"Repair assignments: "
            f"{database_counts['repair_assignments']}\n"
            f"Repair evidence records: "
            f"{database_counts['repair_evidence']}"
        )

    # ==================================================
    # MAIN ANSWER ROUTER
    # ==================================================

    def answer(self, user_question):

        question = user_question.strip().lower()

        if not question:
            return "Please enter a question."

        words = self.get_words(question)

        greetings = {
            "hi",
            "hello",
            "hey",
            "good morning",
            "good afternoon",
            "good evening"
        }

        if question in greetings:
            return (
                "Hello! Welcome to ParkVision-AI Assistant.\n"
                "I can help you understand parking, traffic, "
                "road damage, and repair information.\n"
                "What would you like to know?"
            )

        if words.intersection({
            "help", "options", "capabilities"
        }):
            return (
                "ParkVision-AI Assistant can help with:\n"
                "1. Parking availability and occupancy\n"
                "2. Traffic vehicle counts and congestion\n"
                "3. Road pothole, crack, and alligator damage detection\n"
                "4. Road repair assignments and status\n"
                "5. Overall project statistics\n"
                "\n"
                "Example: How many vehicles were detected?"
            )

        if words.intersection({
            "repair",
            "repairs",
            "assignment",
            "assignments",
            "verified",
            "verification",
            "team",
            "teams"
        }):
            return self.repair_answer()

        if words.intersection({
            "road",
            "damage",
            "pothole",
            "potholes",
            "crack",
            "cracks",
            "alligator"
        }):
            return self.road_answer(question)

        if words.intersection({
            "parking",
            "park",
            "vacant",
            "occupied",
            "occupancy",
            "spaces"
        }):
            return self.parking_answer(question)

        if words.intersection({
            "traffic",
            "vehicle",
            "vehicles",
            "car",
            "cars",
            "bus",
            "buses",
            "truck",
            "trucks",
            "motorcycle",
            "motorcycles",
            "bike",
            "bikes",
            "congestion",
            "density"
        }):
            return self.traffic_answer(question)

        if words.intersection({
            "overview",
            "summary",
            "dashboard",
            "project"
        }):
            return self.overview_answer()

        return (
            "I could not identify that question.\n"
            "Please ask about parking, traffic, road damage, "
            "repair tracking, or the project overview."
        )
