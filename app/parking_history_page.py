from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
)
from PySide6.QtCore import Qt

from backend.parking_history import load_parking_history


class ParkingHistoryPage(QWidget):

    def __init__(self):
        super().__init__()

        self.build_interface()
        self.load_history()

    def build_interface(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)

        # Description

        description = QLabel(
            "View and monitor previously saved parking detection records."
        )

        description.setWordWrap(True)

        description.setStyleSheet("""
            font-size: 14px;
            color: #64748B;
        """)

        main_layout.addWidget(description)

        # Summary

        self.record_count = QLabel("Total Records: 0")

        self.record_count.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #14243A;
            padding: 10px;
            background: white;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
        """)

        main_layout.addWidget(self.record_count)

        # Controls

        controls = QHBoxLayout()

        self.refresh_button = QPushButton("Refresh History")

        self.refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.refresh_button.setStyleSheet("""
            QPushButton {
                background: #2563EB;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 11px 18px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #1D4ED8;
            }

            QPushButton:disabled {
                background: #94A3B8;
            }
        """)

        self.refresh_button.clicked.connect(
            self.load_history
        )

        controls.addWidget(self.refresh_button)
        controls.addStretch()

        main_layout.addLayout(controls)

        # History table

        self.history_table = QTableWidget()

        self.history_table.setColumnCount(6)

        self.history_table.setHorizontalHeaderLabels([
            "Date & Time",
            "Image",
            "Total Spaces",
            "Occupied",
            "Available",
            "Occupancy (%)"
        ])

        self.history_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.history_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.history_table.setAlternatingRowColors(True)

        self.history_table.verticalHeader().setVisible(False)

        self.history_table.setSortingEnabled(False)

        header = self.history_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.history_table.setStyleSheet("""
            QTableWidget {
                background: white;
                alternate-background-color: #F3F6FA;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                gridline-color: #E2E8F0;
                color: #1E293B;
                font-size: 12px;
            }

            QHeaderView::section {
                background: #14243A;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        main_layout.addWidget(self.history_table, 1)

        # Status

        self.status_label = QLabel(
            "Parking history is ready."
        )

        self.status_label.setStyleSheet("""
            color: #64748B;
            font-size: 12px;
            padding: 5px;
        """)

        main_layout.addWidget(self.status_label)

    def load_history(self):

        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("Refreshing...")

        self.status_label.setText(
            "Loading parking history..."
        )

        try:

            # Read latest records from JSON

            records = load_parking_history()

            # Clear previous table contents

            self.history_table.clearContents()
            self.history_table.setRowCount(0)

            # Insert latest records

            self.history_table.setRowCount(len(records))

            for row, record in enumerate(records):

                values = [
                    record.get("date_time", ""),
                    record.get("image") or "N/A",
                    str(record.get("total", 0)),
                    str(record.get("occupied", 0)),
                    str(record.get("available", 0)),
                    str(record.get("occupancy_percentage", 0))
                ]

                for column, value in enumerate(values):

                    item = QTableWidgetItem(value)

                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                    self.history_table.setItem(
                        row,
                        column,
                        item
                    )

            # Update record count

            self.record_count.setText(
                f"Total Records: {len(records)}"
            )

            # Update status

            self.status_label.setText(
                f"Refresh successful! Loaded {len(records)} parking records."
            )

            print(
                f"Parking history refreshed successfully: {len(records)} records"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Parking History Error",
                str(error)
            )

            self.status_label.setText(
                "Unable to refresh parking history."
            )

            print("Parking history error:", error)

        finally:

            self.refresh_button.setEnabled(True)

            self.refresh_button.setText(
                "Refresh History"
            )