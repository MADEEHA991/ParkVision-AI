from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)

from backend.traffic_history import load_traffic_history


class TrafficHistoryPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F6FA;
                color: #202938;
                font-family: Segoe UI;
            }

            QFrame#card {
                background-color: white;
                border: 1px solid #E2E7EF;
                border-radius: 10px;
            }

            QLabel#heading {
                font-size: 21px;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#metric {
                font-size: 24px;
                font-weight: bold;
                color: #1769AA;
            }

            QLabel#metric_title {
                color: #64748B;
                font-size: 10pt;
            }

            QPushButton {
                background-color: #1769AA;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 18px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #10558C;
            }

            QTableWidget {
                background-color: white;
                border: 1px solid #E2E7EF;
                border-radius: 8px;
                gridline-color: #E2E7EF;
                selection-background-color: #DCEBFA;
                selection-color: #172B4D;
            }

            QHeaderView::section {
                background-color: #EAF0F7;
                color: #172B4D;
                padding: 9px;
                border: none;
                font-weight: bold;
            }
        """)

        self.build_ui()
        self.load_records()

    def build_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 15, 20, 20)
        main_layout.setSpacing(15)

        # Heading and refresh button

        header_layout = QHBoxLayout()

        heading = QLabel("Traffic History")
        heading.setObjectName("heading")

        self.refresh_button = QPushButton("Refresh Records")
        self.refresh_button.clicked.connect(self.load_records)

        header_layout.addWidget(heading)
        header_layout.addStretch()
        header_layout.addWidget(self.refresh_button)

        main_layout.addLayout(header_layout)

        description = QLabel(
            "Previously saved AI traffic monitoring reports."
        )

        description.setStyleSheet("color: #64748B;")

        main_layout.addWidget(description)

        # Summary cards

        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(12)

        self.report_value = self.create_metric_card(
            summary_layout,
            "TOTAL REPORTS"
        )

        self.vehicle_value = self.create_metric_card(
            summary_layout,
            "TOTAL VEHICLES"
        )

        self.latest_value = self.create_metric_card(
            summary_layout,
            "LATEST REPORT"
        )

        main_layout.addLayout(summary_layout)

        # History table

        table_card = QFrame()
        table_card.setObjectName("card")

        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(12, 12, 12, 12)

        table_heading = QLabel("Saved Traffic Reports")
        table_heading.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #172B4D;"
        )

        table_layout.addWidget(table_heading)

        self.table = QTableWidget()

        columns = [
            "Date & Time",
            "Video",
            "Cars",
            "Buses",
            "Trucks",
            "Motorcycles",
            "Total",
            "Density",
            "Congestion",
            "Duration (sec)"
        ]

        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        header.setStretchLastSection(True)

        table_layout.addWidget(self.table)

        main_layout.addWidget(table_card, 1)

        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #64748B;")

        main_layout.addWidget(self.status_label)

    def create_metric_card(self, parent_layout, title):

        card = QFrame()
        card.setObjectName("card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 12, 15, 12)

        title_label = QLabel(title)
        title_label.setObjectName("metric_title")

        value_label = QLabel("0")
        value_label.setObjectName("metric")

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        parent_layout.addWidget(card)

        return value_label

    def load_records(self):

        try:
            records = load_traffic_history()

            self.table.setRowCount(0)

            total_vehicles = sum(
                int(record.get("total_vehicles", 0))
                for record in records
            )

            self.report_value.setText(str(len(records)))
            self.vehicle_value.setText(str(total_vehicles))

            if records:
                self.latest_value.setText("Available")
            else:
                self.latest_value.setText("None")

            # Display newest reports first.
            for record in reversed(records):

                counts = record.get("vehicle_counts", {})

                values = [
                    record.get("date_time", ""),
                    record.get("video_name", ""),
                    counts.get("car", 0),
                    counts.get("bus", 0),
                    counts.get("truck", 0),
                    counts.get("motorcycle", 0),
                    record.get("total_vehicles", 0),
                    record.get("density", ""),
                    record.get("congestion", ""),
                    record.get("duration_seconds", 0),
                ]

                row = self.table.rowCount()
                self.table.insertRow(row)

                for column, value in enumerate(values):

                    item = QTableWidgetItem(str(value))

                    if column in (2, 3, 4, 5, 6, 9):
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )

                    self.table.setItem(row, column, item)

            self.status_label.setText(
                f"Loaded {len(records)} traffic report(s) successfully."
            )

        except Exception as error:

            self.status_label.setText(
                f"Unable to load traffic history: {error}"
            )