import json
from pathlib import Path

import folium

from app_paths import data_path, seed_user_file

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QComboBox,
)


# Prepare user history files.
for filename in (
    "parking_history.json",
    "traffic_history.json",
    "road_damage_history.json",
):
    seed_user_file(Path("data") / filename)


class InteractiveMapPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("ParkVision-AI Interactive Map")

        self.current_filter = "All Locations"

        self.parking_history = []
        self.traffic_history = []
        self.road_history = []

        self.load_project_data()
        self.build_ui()
        self.refresh_map()

    def load_json(self, filename):

        file_path = data_path(Path("data") / filename)

        try:
            if file_path.exists():
                with open(file_path, "r", encoding="utf-8") as file:
                    data = json.load(file)

                return data if isinstance(data, list) else []

        except (OSError, json.JSONDecodeError) as error:
            print(f"Error loading {filename}: {error}")

        return []

    def load_project_data(self):

        self.parking_history = self.load_json("parking_history.json")
        self.traffic_history = self.load_json("traffic_history.json")
        self.road_history = self.load_json("road_damage_history.json")

    def build_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(14)

        title = QLabel("Interactive Smart City Map")
        title.setStyleSheet("""
            font-size: 26px;
            font-weight: bold;
            color: #172B4D;
        """)

        subtitle = QLabel(
            "Explore parking, traffic and road damage information."
        )
        subtitle.setStyleSheet(
            "font-size: 13px; color: #64748B;"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(12)

        self.parking_label = self.create_stat_card(
            stats_layout, "PARKING RECORDS", "0"
        )

        self.traffic_label = self.create_stat_card(
            stats_layout, "TRAFFIC RECORDINGS", "0"
        )

        self.road_label = self.create_stat_card(
            stats_layout, "ROAD DAMAGE REPORTS", "0"
        )

        main_layout.addLayout(stats_layout)

        controls = QHBoxLayout()

        filter_label = QLabel("Filter locations:")
        filter_label.setStyleSheet(
            "font-weight: bold; color: #334155;"
        )

        self.filter_box = QComboBox()
        self.filter_box.addItems([
            "All Locations",
            "Parking",
            "Traffic",
            "Road Damage"
        ])

        self.filter_box.currentTextChanged.connect(
            self.change_filter
        )

        refresh_button = QPushButton("Refresh Map")
        refresh_button.setStyleSheet("""
            QPushButton {
                background: #2563EB;
                color: white;
                padding: 9px 18px;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #1D4ED8;
            }
        """)

        refresh_button.clicked.connect(self.refresh_map)

        controls.addWidget(filter_label)
        controls.addWidget(self.filter_box)
        controls.addStretch()
        controls.addWidget(refresh_button)

        main_layout.addLayout(controls)

        self.map_view = QWebEngineView()
        self.map_view.setMinimumHeight(450)

        settings = self.map_view.settings()

        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,
            True
        )

        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls,
            True
        )

        settings.setAttribute(
            QWebEngineSettings.WebAttribute.JavascriptEnabled,
            True
        )

        self.map_view.loadFinished.connect(self.on_map_loaded)

        main_layout.addWidget(self.map_view, 1)

        notice = QLabel(
            "Note: Map markers currently use illustrative coordinates. "
            "Actual GPS coordinates are not available in the existing "
            "detection history files."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet("""
            background: #FFF7ED;
            color: #9A3412;
            padding: 10px;
            border-radius: 6px;
        """)

        main_layout.addWidget(notice)

    def create_stat_card(self, parent, title, value):

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 12, 15, 12)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: #64748B;
            font-size: 11px;
            font-weight: bold;
        """)

        value_label = QLabel(value)
        value_label.setStyleSheet("""
            color: #172B4D;
            font-size: 26px;
            font-weight: bold;
        """)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        parent.addWidget(card)

        return value_label

    def change_filter(self, value):

        self.current_filter = value
        self.refresh_map()

    def on_map_loaded(self, success):

        if success:
            print("Interactive map HTML loaded successfully.")
        else:
            print("Map HTML loading failed. Check WebEngine/CDN access.")

    def refresh_map(self):

        self.load_project_data()

        self.parking_label.setText(str(len(self.parking_history)))
        self.traffic_label.setText(str(len(self.traffic_history)))
        self.road_label.setText(str(len(self.road_history)))

        city_map = folium.Map(
            location=[12.2958, 76.6394],
            zoom_start=13,
            control_scale=True,
            tiles="OpenStreetMap"
        )

        folium.Marker(
            location=[12.2958, 76.6394],
            popup="""
                <b>ParkVision-AI Demonstration Centre</b><br>
                Mysuru<br>
                Illustrative location
            """,
            tooltip="Demonstration Centre",
            icon=folium.Icon(color="blue", icon="info-sign")
        ).add_to(city_map)

        if self.current_filter in ("All Locations", "Parking"):

            folium.Marker(
                location=[12.3000, 76.6450],
                popup=f"""
                    <b>Parking Demonstration</b><br>
                    Historical records: {len(self.parking_history)}<br>
                    This is not a verified GPS location.
                """,
                tooltip="Parking",
                icon=folium.Icon(color="green", icon="info-sign")
            ).add_to(city_map)

        if self.current_filter in ("All Locations", "Traffic"):

            folium.Marker(
                location=[12.2900, 76.6300],
                popup=f"""
                    <b>Traffic Demonstration</b><br>
                    Recordings: {len(self.traffic_history)}<br>
                    This is not a verified GPS location.
                """,
                tooltip="Traffic Monitoring",
                icon=folium.Icon(color="orange", icon="info-sign")
            ).add_to(city_map)

        if self.current_filter in ("All Locations", "Road Damage"):

            folium.Marker(
                location=[12.3050, 76.6250],
                popup=f"""
                    <b>Road Damage Demonstration</b><br>
                    Reports: {len(self.road_history)}<br>
                    This is not a verified GPS location.
                """,
                tooltip="Road Damage",
                icon=folium.Icon(color="red", icon="warning-sign")
            ).add_to(city_map)

        folium.LayerControl().add_to(city_map)

        map_path = data_path("data/interactive_map.html")
        city_map.save(str(map_path))

        self.map_view.setUrl(
            QUrl.fromLocalFile(str(map_path.resolve()))
        )