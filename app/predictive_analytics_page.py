from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QTableWidget,
    QTableWidgetItem, QHeaderView, QScrollArea,
    QMessageBox
)
from PySide6.QtCore import Qt

from backend.predictive_analytics import get_all_analytics


class PredictiveAnalyticsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QWidget {
                background-color: #F5F7FB;
                color: #1E293B;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QLabel#pageTitle {
                font-size: 25px;
                font-weight: 700;
                color: #14213D;
            }

            QLabel#subtitle {
                color: #64748B;
                font-size: 13px;
            }

            QFrame#metricCard {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }

            QLabel#metricTitle {
                color: #64748B;
                font-size: 12px;
                font-weight: 600;
            }

            QLabel#metricValue {
                color: #14213D;
                font-size: 25px;
                font-weight: 700;
            }

            QFrame#sectionCard {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }

            QLabel#sectionTitle {
                color: #14213D;
                font-size: 16px;
                font-weight: 700;
            }

            QLabel#infoText {
                color: #475569;
                font-size: 13px;
            }

            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px 18px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }

            QTableWidget {
                background-color: white;
                border: none;
                gridline-color: #E2E8F0;
                selection-background-color: #DBEAFE;
                selection-color: #1E293B;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #475569;
                padding: 9px;
                border: none;
                font-weight: 600;
            }
        """)

        self.setup_ui()
        self.refresh_analytics()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 22, 24, 22)
        main_layout.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("Predictive Analytics")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Historical insights and data-driven smart city analytics"
        )
        subtitle.setObjectName("subtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        self.refresh_button = QPushButton("Refresh Analytics")
        self.refresh_button.clicked.connect(lambda: self.refresh_analytics(show_message=True))

        header.addLayout(title_layout)
        header.addStretch()
        header.addWidget(self.refresh_button)

        main_layout.addLayout(header)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setSpacing(18)
        self.content_layout.setContentsMargins(0, 0, 8, 0)

        # Metric cards
        self.metrics_grid = QGridLayout()
        self.metrics_grid.setSpacing(14)

        self.parking_card = self.create_metric_card(
            "PARKING RECORDS", "0"
        )
        self.traffic_card = self.create_metric_card(
            "VEHICLES ANALYSED", "0"
        )
        self.damage_card = self.create_metric_card(
            "ROAD DAMAGE DETECTIONS", "0"
        )
        self.occupancy_card = self.create_metric_card(
            "LATEST OCCUPANCY", "0%"
        )

        self.metrics_grid.addWidget(self.parking_card, 0, 0)
        self.metrics_grid.addWidget(self.traffic_card, 0, 1)
        self.metrics_grid.addWidget(self.damage_card, 0, 2)
        self.metrics_grid.addWidget(self.occupancy_card, 0, 3)

        self.content_layout.addLayout(self.metrics_grid)

        # Parking section
        self.parking_section = self.create_section(
            "Smart Parking Analytics"
        )
        self.parking_details = QLabel("Loading parking analytics...")
        self.parking_details.setObjectName("infoText")
        self.parking_details.setWordWrap(True)

        self.parking_section.layout().addWidget(
            self.parking_details
        )

        self.content_layout.addWidget(self.parking_section)

        # Traffic section
        self.traffic_section = self.create_section(
            "Traffic Analytics"
        )
        self.traffic_details = QLabel("Loading traffic analytics...")
        self.traffic_details.setObjectName("infoText")
        self.traffic_details.setWordWrap(True)

        self.traffic_section.layout().addWidget(
            self.traffic_details
        )

        self.content_layout.addWidget(self.traffic_section)

        # Road damage section
        self.damage_section = self.create_section(
            "Road Damage Analytics"
        )
        self.damage_details = QLabel("Loading road damage analytics...")
        self.damage_details.setObjectName("infoText")
        self.damage_details.setWordWrap(True)

        self.damage_section.layout().addWidget(
            self.damage_details
        )

        self.content_layout.addWidget(self.damage_section)

        # Recent parking records table
        self.history_section = self.create_section(
            "Recent Parking History"
        )

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels([
            "Date and Time",
            "Total Spaces",
            "Occupied",
            "Available",
            "Occupancy"
        ])

        self.history_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.history_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.history_table.setAlternatingRowColors(True)
        self.history_table.setMinimumHeight(250)

        self.history_section.layout().addWidget(
            self.history_table
        )

        self.content_layout.addWidget(self.history_section)

        # Forecast limitations
        self.notice_section = self.create_section(
            "Forecast Reliability"
        )

        self.notice_details = QLabel("")
        self.notice_details.setObjectName("infoText")
        self.notice_details.setWordWrap(True)

        self.notice_section.layout().addWidget(
            self.notice_details
        )

        self.content_layout.addWidget(self.notice_section)

        self.content_layout.addStretch()

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def create_metric_card(self, heading, value):

        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(115)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 15, 16, 15)
        layout.setSpacing(9)

        heading_label = QLabel(heading)
        heading_label.setObjectName("metricTitle")

        value_label = QLabel(value)
        value_label.setObjectName("metricValue")

        layout.addWidget(heading_label)
        layout.addWidget(value_label)
        layout.addStretch()

        card.value_label = value_label

        return card

    def create_section(self, heading):

        section = QFrame()
        section.setObjectName("sectionCard")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        title = QLabel(heading)
        title.setObjectName("sectionTitle")

        layout.addWidget(title)

        return section

    def refresh_analytics(self, show_message=False):

        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("Refreshing...")

        success = False

        try:
            data = get_all_analytics()

            self.update_metric_cards(data)
            self.update_parking(data["parking"])
            self.update_traffic(data["traffic"])
            self.update_damage(data["road_damage"])
            self.update_history(data["parking"]["records"])
            self.update_reliability(data)

            success = True

        except Exception as error:
            QMessageBox.critical(
                self,
                "Analytics Error",
                f"Unable to load analytics:\n{error}"
            )

        finally:
            self.refresh_button.setEnabled(True)
            self.refresh_button.setText("Refresh Analytics")

        if success and show_message:
            QMessageBox.information(
                self,
                "Analytics Updated",
                "Analytics refreshed successfully."
            )

    def update_metric_cards(self, data):

        parking = data["parking"]
        traffic = data["traffic"]
        damage = data["road_damage"]

        self.parking_card.value_label.setText(
            str(parking["record_count"])
        )

        self.traffic_card.value_label.setText(
            str(traffic["total_vehicles"])
        )

        self.damage_card.value_label.setText(
            str(damage["total_detections"])
        )

        self.occupancy_card.value_label.setText(
            f'{parking["latest_occupancy"]:.2f}%'
        )

    def update_parking(self, parking):

        change = parking.get("change")

        if change is None:
            trend_text = "Not enough observations for comparison"
        else:
            trend_text = (
                f'{parking["trend"]} ({change:+.2f} percentage points)'
            )

        baseline = parking.get("baseline_occupancy")

        baseline_text = (
            f"{baseline:.2f}% (historical reference only)"
            if baseline is not None else "Not available"
        )

        text = (
            f'Records analysed: {parking["record_count"]}\n'
            f'Average recorded occupancy: '
            f'{parking["average_occupancy"]:.2f}%\n'
            f'Latest occupancy: {parking["latest_occupancy"]:.2f}%\n'
            f'Average available spaces: '
            f'{parking["average_available"]:.2f}\n'
            f'Minimum occupancy: {parking["minimum_occupancy"]:.2f}%\n'
            f'Maximum occupancy: {parking["maximum_occupancy"]:.2f}%\n'
            f'Recent trend: {trend_text}\n'
            f'Historical baseline: {baseline_text}'
        )

        self.parking_details.setText(text)

    def update_traffic(self, traffic):

        vehicle_text = "\n".join(
            f"• {vehicle.title()}: {count}"
            for vehicle, count in traffic["vehicle_counts"].items()
        )

        if not vehicle_text:
            vehicle_text = "No vehicle category data available"

        congestion_text = "\n".join(
            f"• {level}: {count} recording(s)"
            for level, count in traffic["congestion_counts"].items()
        )

        if not congestion_text:
            congestion_text = "No congestion data available"

        text = (
            f'Recordings analysed: {traffic["record_count"]}\n'
            f'Total vehicles detected: {traffic["total_vehicles"]}\n'
            f'Latest congestion: {traffic["latest_congestion"]}\n'
            f'Latest density: {traffic["latest_density"]}\n\n'
            f'VEHICLE BREAKDOWN\n{vehicle_text}\n\n'
            f'CONGESTION SUMMARY\n{congestion_text}\n\n'
            f'Forecast status: {traffic["forecast_status"]}'
        )

        self.traffic_details.setText(text)

    def update_damage(self, damage):

        damage_text = "\n".join(
            f"• {kind.title()}: {count}"
            for kind, count in damage["damage_types"].items()
        )

        if not damage_text:
            damage_text = "No damage types recorded"

        text = (
            f'Reports analysed: {damage["record_count"]}\n'
            f'Total detections: {damage["total_detections"]}\n'
            f'Average detection confidence: '
            f'{damage["average_confidence"]:.2f}%\n\n'
            f'DAMAGE BREAKDOWN\n{damage_text}'
        )

        self.damage_details.setText(text)

    def update_history(self, records):

        self.history_table.setRowCount(0)

        # Show the most recent 15 records.
        recent_records = list(reversed(records[-15:]))

        for record in recent_records:

            row = self.history_table.rowCount()
            self.history_table.insertRow(row)

            date_value = record.get("date")

            date_text = (
                date_value.strftime("%d-%m-%Y %H:%M:%S")
                if date_value else "Unknown"
            )

            values = [
                date_text,
                str(record["total"]),
                str(record["occupied"]),
                str(record["available"]),
                f'{record["occupancy"]:.2f}%'
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.history_table.setItem(
                    row, column, item
                )

    def update_reliability(self, data):

        parking = data["parking"]
        traffic = data["traffic"]

        text = (
            "PARKING\n"
            "The available records are concentrated in a short period "
            "and contain repeated occupancy readings. The displayed "
            "average and baseline are descriptive statistics, not a "
            "validated future forecast.\n\n"
            "TRAFFIC\n"
            f'{traffic["forecast_status"]}. '
            "More traffic recordings across different days and times "
            "are needed to establish reliable trends.\n\n"
            "RECOMMENDATION\n"
            "Continue collecting parking and traffic observations "
            "at regular intervals. This will improve the reliability "
            "of future demand and congestion models."
        )

        self.notice_details.setText(text)