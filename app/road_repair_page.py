from pathlib import Path

from PySide6.QtCore import QDate, Qt, QUrl
from PySide6.QtGui import QDesktopServices

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QGroupBox,
    QFormLayout,
    QLineEdit,
    QDateEdit,
    QComboBox,
    QFileDialog,
    QMessageBox,
    QScrollArea,
    QFrame,
)

from backend.road_repair_manager import RoadRepairManager


class RoadRepairPage(QWidget):

    def __init__(self):
        super().__init__()

        self.manager = RoadRepairManager()
        self.report_rows = []

        self.build_interface()

        self.evidence_table.itemSelectionChanged.connect(
            self.update_pdf_button_state
        )

        self.refresh_reports()

    def build_interface(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(15)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        # Page heading

        heading = QLabel("Road Repair Management")
        heading.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #172B4D;"
        )
        layout.addWidget(heading)

        description = QLabel(
            "Manage road damage reports, assign repair teams, "
            "track progress and save repair evidence."
        )
        description.setStyleSheet("color: #64748B;")
        layout.addWidget(description)

        # Summary cards

        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(10)

        self.summary_labels = {}

        summary_items = [
            ("total_reports", "Total Reports"),
            ("reported", "Reported"),
            ("assigned", "Assigned"),
            ("in_progress", "In Progress"),
            ("completed", "Completed"),
            ("verified", "Verified"),
        ]

        for key, title in summary_items:

            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background: white;
                    border: 1px solid #E2E8F0;
                    border-radius: 9px;
                }
            """)

            card_layout = QVBoxLayout(card)

            title_label = QLabel(title)
            title_label.setStyleSheet(
                "color: #64748B; font-size: 11px;"
            )

            value_label = QLabel("0")
            value_label.setStyleSheet(
                "font-size: 23px; font-weight: bold; "
                "color: #14243A;"
            )

            card_layout.addWidget(title_label)
            card_layout.addWidget(value_label)

            self.summary_labels[key] = value_label
            summary_layout.addWidget(card)

        layout.addLayout(summary_layout)

        # Road damage reports

        reports_group = QGroupBox("Road Damage Reports")
        reports_layout = QVBoxLayout(reports_group)

        refresh_button = QPushButton("Refresh Reports")
        refresh_button.clicked.connect(self.refresh_reports)
        reports_layout.addWidget(refresh_button)

        self.reports_table = QTableWidget()
        self.reports_table.setColumnCount(8)

        self.reports_table.setHorizontalHeaderLabels([
            "Report ID",
            "Reported At",
            "Damage Type",
            "Detections",
            "Report Status",
            "Repair Team",
            "Expected Completion",
            "Repair Status",
        ])

        self.reports_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.reports_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.reports_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.reports_table.setWordWrap(False)
        self.reports_table.setMinimumHeight(200)

        self.reports_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.reports_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.reports_table.setHorizontalScrollMode(
            QAbstractItemView.ScrollMode.ScrollPerPixel
        )

        self.reports_table.verticalHeader().setVisible(False)
        self.reports_table.verticalHeader().setDefaultSectionSize(36)

        header = self.reports_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )

        header.setStretchLastSection(False)

        header.setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft |
            Qt.AlignmentFlag.AlignVCenter
        )

        column_widths = [
            80, 140, 110, 85, 120, 145, 145, 125
        ]

        for column, width in enumerate(column_widths):
            self.reports_table.setColumnWidth(column, width)

        self.reports_table.itemSelectionChanged.connect(
            self.load_selected_report
        )

        reports_layout.addWidget(self.reports_table)
        layout.addWidget(reports_group)

        # Assign repair team

        assignment_group = QGroupBox("Assign Repair Team")
        assignment_layout = QFormLayout(assignment_group)

        self.team_input = QLineEdit()
        self.team_input.setPlaceholderText(
            "Enter repair team name"
        )

        self.expected_date = QDateEdit()
        self.expected_date.setCalendarPopup(True)
        self.expected_date.setDisplayFormat("yyyy-MM-dd")
        self.expected_date.setDate(QDate.currentDate())
        self.expected_date.setMinimumDate(QDate.currentDate())

        self.assignment_remarks = QLineEdit()
        self.assignment_remarks.setPlaceholderText(
            "Enter assignment remarks"
        )

        assignment_layout.addRow(
            "Repair Team:", self.team_input
        )

        assignment_layout.addRow(
            "Expected Completion:", self.expected_date
        )

        assignment_layout.addRow(
            "Remarks:", self.assignment_remarks
        )

        assign_button = QPushButton("Assign Repair Team")
        assign_button.clicked.connect(self.assign_repair)

        assignment_layout.addRow(assign_button)
        layout.addWidget(assignment_group)

        # Update repair progress

        status_group = QGroupBox("Update Repair Progress")
        status_layout = QFormLayout(status_group)

        self.status_combo = QComboBox()
        self.status_combo.addItem("Assigned", "assigned")
        self.status_combo.addItem("In Progress", "in_progress")
        self.status_combo.addItem("Completed", "completed")
        self.status_combo.addItem("Verified", "verified")

        self.status_remarks = QLineEdit()
        self.status_remarks.setPlaceholderText(
            "Enter progress or verification remarks"
        )

        status_layout.addRow(
            "Repair Status:", self.status_combo
        )

        status_layout.addRow(
            "Remarks:", self.status_remarks
        )

        self.update_status_button = QPushButton(
            "Update Repair Status"
        )

        self.update_status_button.setEnabled(False)

        self.update_status_button.clicked.connect(
            self.update_repair_status
        )

        status_layout.addRow(self.update_status_button)
        layout.addWidget(status_group)

        # Repair evidence

        evidence_group = QGroupBox(
            "Before and After Repair Evidence"
        )

        evidence_layout = QFormLayout(evidence_group)

        self.evidence_type = QComboBox()
        self.evidence_type.addItem("Before Repair", "before")
        self.evidence_type.addItem("After Repair", "after")
        self.evidence_type.addItem("Other Evidence", "other")

        file_layout = QHBoxLayout()

        self.evidence_path = QLineEdit()
        self.evidence_path.setReadOnly(True)
        self.evidence_path.setPlaceholderText(
            "Select an evidence image"
        )

        browse_button = QPushButton("Browse Image")
        browse_button.clicked.connect(self.browse_evidence)

        file_layout.addWidget(self.evidence_path)
        file_layout.addWidget(browse_button)

        self.evidence_remarks = QLineEdit()
        self.evidence_remarks.setPlaceholderText(
            "Enter evidence remarks"
        )

        evidence_layout.addRow(
            "Evidence Type:", self.evidence_type
        )

        evidence_layout.addRow(
            "Image:", file_layout
        )

        evidence_layout.addRow(
            "Remarks:", self.evidence_remarks
        )

        save_evidence_button = QPushButton(
            "Save Repair Evidence"
        )

        save_evidence_button.clicked.connect(
            self.save_evidence
        )

        evidence_layout.addRow(save_evidence_button)
        layout.addWidget(evidence_group)

        # Saved evidence records

        evidence_history_group = QGroupBox(
            "Saved Evidence Records"
        )

        evidence_history_layout = QVBoxLayout(
            evidence_history_group
        )

        self.evidence_table = QTableWidget()
        self.evidence_table.setColumnCount(4)

        self.evidence_table.setHorizontalHeaderLabels([
            "Evidence ID",
            "Type",
            "Uploaded At",
            "File / Cloudinary URL",
        ])

        self.evidence_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.evidence_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.evidence_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.evidence_table.setWordWrap(False)
        self.evidence_table.setMinimumHeight(150)

        self.evidence_table.verticalHeader().setVisible(False)

        evidence_header = self.evidence_table.horizontalHeader()

        evidence_header.setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )

        evidence_header.setStretchLastSection(False)

        evidence_widths = [90, 100, 160, 400]

        for column, width in enumerate(evidence_widths):
            self.evidence_table.setColumnWidth(column, width)

        self.evidence_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        evidence_history_layout.addWidget(
            self.evidence_table
        )

        self.generate_pdf_button = QPushButton(
            "Generate Evidence PDF Report"
        )

        self.generate_pdf_button.setEnabled(False)

        self.generate_pdf_button.clicked.connect(
            self.generate_evidence_pdf
        )

        evidence_history_layout.addWidget(
            self.generate_pdf_button
        )

        layout.addWidget(evidence_history_group)

        # Page styling

        self.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #DCE3ED;
                border-radius: 9px;
                margin-top: 12px;
                padding: 12px;
                font-weight: bold;
                color: #172B4D;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 5px;
            }

            QLineEdit, QComboBox, QDateEdit {
                background: white;
                border: 1px solid #CBD5E1;
                border-radius: 5px;
                padding: 7px;
                min-height: 22px;
            }

            QPushButton {
                background: #2563EB;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 9px 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #1D4ED8;
            }

            QPushButton:disabled {
                background: #94A3B8;
                color: white;
            }

            QTableWidget {
                background: white;
                border: 1px solid #E2E8F0;
                gridline-color: #E2E8F0;
            }

            QTableWidget::item {
                padding: 5px;
            }

            QHeaderView::section {
                background: #EAF0F7;
                color: #172B4D;
                padding: 7px;
                border: none;
                font-weight: bold;
            }
        """)

    # Refresh road damage reports

    def refresh_reports(self, select_report_id=None):

        try:
            self.report_rows = self.manager.get_reports()
            summary = self.manager.get_summary()

            for key, label in self.summary_labels.items():
                label.setText(str(summary.get(key, 0)))

            self.reports_table.setRowCount(0)

            for report in self.report_rows:

                row = self.reports_table.rowCount()
                self.reports_table.insertRow(row)

                values = [
                    report.get("report_id"),
                    report.get("reported_at"),
                    report.get("damage_type"),
                    report.get("total_detections"),
                    report.get("report_status"),
                    report.get("assigned_team") or "Not assigned",
                    report.get("expected_completion") or "-",
                    report.get("repair_status") or "Not started",
                ]

                for column, value in enumerate(values):

                    item = QTableWidgetItem(str(value))
                    item.setToolTip(str(value))

                    self.reports_table.setItem(
                        row,
                        column,
                        item
                    )

            if select_report_id is not None:

                for row in range(self.reports_table.rowCount()):

                    item = self.reports_table.item(row, 0)

                    if item and int(item.text()) == int(select_report_id):

                        self.reports_table.setCurrentCell(row, 0)
                        self.reports_table.selectRow(row)
                        self.load_selected_report()
                        break

            else:
                self.update_status_button.setEnabled(False)

        except Exception as error:

            QMessageBox.critical(
                self,
                "Report Loading Error",
                str(error)
            )
        # Get selected report ID

    def get_selected_report(self):

        row = self.reports_table.currentRow()

        if row < 0:

            QMessageBox.warning(
                self,
                "Select Report",
                "Please select a road damage report first."
            )

            return None

        item = self.reports_table.item(row, 0)

        if item is None:
            return None

        try:
            return int(item.text())

        except ValueError:
            return None

    def get_current_report_id(self):

        row = self.reports_table.currentRow()

        if row < 0:
            return None

        item = self.reports_table.item(row, 0)

        if item is None:
            return None

        try:
            return int(item.text())

        except ValueError:
            return None

    # Load selected report information

    def load_selected_report(self):

        report_id = self.get_current_report_id()

        if report_id is None:

            self.update_status_button.setEnabled(False)
            self.evidence_table.setRowCount(0)
            self.generate_pdf_button.setEnabled(False)

            return

        report = next(
            (
                item for item in self.report_rows
                if int(item["report_id"]) == report_id
            ),
            None
        )

        if report is None:

            self.update_status_button.setEnabled(False)
            return

        self.team_input.setText(
            report.get("assigned_team") or ""
        )

        self.assignment_remarks.setText(
            report.get("remarks") or ""
        )

        status = report.get("repair_status") or "assigned"

        index = self.status_combo.findData(status)

        if index >= 0:
            self.status_combo.setCurrentIndex(index)

        has_assignment = bool(
            report.get("assignment_id")
        )

        self.update_status_button.setEnabled(
            has_assignment
        )

        self.refresh_evidence(report_id)

    # Assign repair team

    def assign_repair(self):

        report_id = self.get_selected_report()

        if report_id is None:
            return

        team = self.team_input.text().strip()

        if not team:

            QMessageBox.warning(
                self,
                "Missing Team",
                "Please enter a repair team name."
            )

            self.team_input.setFocus()
            return

        report = next(
            (
                item for item in self.report_rows
                if int(item["report_id"]) == report_id
            ),
            None
        )

        if report and report.get("assignment_id"):

            answer = QMessageBox.question(
                self,
                "New Assignment",
                "This report already has an assignment. "
                "Create a new assignment record and retain "
                "the previous assignment history?"
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

        expected = self.expected_date.date().toString(
            "yyyy-MM-dd"
        )

        remarks = self.assignment_remarks.text().strip()

        try:

            self.manager.assign_repair(
                report_id,
                team,
                expected,
                remarks or None
            )

            # Refresh and reselect the same report.
            self.refresh_reports(report_id)

            # Make the status button available after assignment.
            self.load_selected_report()

            QMessageBox.information(
                self,
                "Assignment Saved",
                "Repair team assigned successfully."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Assignment Error",
                str(error)
            )

    # Update repair status

    def update_repair_status(self):

        report_id = self.get_selected_report()

        if report_id is None:
            return

        report = next(
            (
                item for item in self.report_rows
                if int(item["report_id"]) == report_id
            ),
            None
        )

        if not report:

            QMessageBox.warning(
                self,
                "Report Not Found",
                "The selected road damage report could not be found."
            )

            return

        if not report.get("assignment_id"):

            QMessageBox.warning(
                self,
                "No Assignment",
                "Assign a repair team before updating status."
            )

            self.update_status_button.setEnabled(False)
            return

        assignment_id = report["assignment_id"]

        status = self.status_combo.currentData()

        remarks = self.status_remarks.text().strip()

        if not status:

            QMessageBox.warning(
                self,
                "Select Status",
                "Please select a repair status."
            )

            return

        self.update_status_button.setEnabled(False)

        try:

            self.manager.update_repair_status(
                assignment_id,
                status,
                remarks or None
            )

            self.refresh_reports(report_id)

            self.load_selected_report()

            self.status_remarks.clear()

            QMessageBox.information(
                self,
                "Status Updated",
                "Repair status updated successfully."
            )

        except Exception as error:

            self.update_status_button.setEnabled(True)

            QMessageBox.critical(
                self,
                "Status Update Error",
                str(error)
            )

    # Browse repair evidence image

    def browse_evidence(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Repair Evidence",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )

        if file_path:
            self.evidence_path.setText(file_path)

    # Save repair evidence

    def save_evidence(self):

        report_id = self.get_selected_report()

        if report_id is None:
            return

        file_path = self.evidence_path.text().strip()

        if not file_path or not Path(file_path).is_file():

            QMessageBox.warning(
                self,
                "Select Image",
                "Please select a valid evidence image."
            )

            return

        evidence_type = self.evidence_type.currentData()

        remarks = self.evidence_remarks.text().strip()

        cloudinary_result = {}
        upload_error = None

        try:

            from backend.cloudinary_manager import upload_image

            cloudinary_result = upload_image(
                file_path,
                folder="parkvision/repair_evidence"
            )

        except Exception as error:

            upload_error = str(error)

        try:

            evidence_id = self.manager.add_repair_evidence(
                report_id,
                evidence_type,
                file_path,
                cloudinary_public_id=cloudinary_result.get(
                    "public_id"
                ),
                cloudinary_url=cloudinary_result.get(
                    "secure_url"
                ),
                remarks=remarks or None
            )

            self.refresh_evidence(report_id)

            self.evidence_path.clear()
            self.evidence_remarks.clear()

            message = (
                f"Evidence saved successfully.\n"
                f"Evidence ID: {evidence_id}\n"
                f"Saved locally in SQLite."
            )

            if cloudinary_result:

                message += "\nCloudinary upload successful."

            else:

                message += (
                    "\nCloudinary upload was not successful. "
                    "The local evidence record was still saved."
                )

            QMessageBox.information(
                self,
                "Evidence Saved",
                message
            )

            if upload_error:
                print("Cloudinary upload error:", upload_error)

        except Exception as error:

            QMessageBox.critical(
                self,
                "Evidence Error",
                str(error)
            )

    # Refresh evidence history

    def refresh_evidence(self, report_id):

        try:

            evidence = self.manager.get_repair_evidence(
                report_id
            )

            self.evidence_table.setRowCount(0)
            self.generate_pdf_button.setEnabled(False)

            for item in evidence:

                row = self.evidence_table.rowCount()
                self.evidence_table.insertRow(row)

                local_path = item.get("local_file_path") or ""
                cloud_url = item.get("cloudinary_url")

                file_display = (
                    cloud_url or Path(local_path).name
                )

                values = [
                    item.get("id"),
                    item.get("evidence_type"),
                    item.get("uploaded_at"),
                    file_display,
                ]

                for column, value in enumerate(values):

                    table_item = QTableWidgetItem(str(value))
                    table_item.setToolTip(str(value))

                    self.evidence_table.setItem(
                        row,
                        column,
                        table_item
                    )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Evidence Loading Error",
                str(error)
            )

    # Enable PDF button when evidence is selected

    def update_pdf_button_state(self):

        selected = (
            self.evidence_table.currentRow() >= 0
            and self.evidence_table.rowCount() > 0
        )

        self.generate_pdf_button.setEnabled(selected)

    # Generate PDF report for selected evidence

    def generate_evidence_pdf(self):

        row = self.evidence_table.currentRow()

        if row < 0:

            QMessageBox.warning(
                self,
                "Select Evidence",
                "Please select an evidence record first."
            )

            return

        evidence_item = self.evidence_table.item(row, 0)

        if evidence_item is None:

            QMessageBox.warning(
                self,
                "Evidence Error",
                "Unable to read the selected evidence ID."
            )

            return

        try:
            evidence_id = int(evidence_item.text())

        except ValueError:

            QMessageBox.warning(
                self,
                "Evidence Error",
                "Invalid evidence ID."
            )

            return

        output_dir = QFileDialog.getExistingDirectory(
            self,
            "Select PDF Report Save Location",
            str(Path.home())
        )

        if not output_dir:
            return

        try:

            from backend.report_generator import (
                generate_evidence_report
            )

            pdf_path = generate_evidence_report(
                evidence_id,
                output_dir=output_dir
            )

            if not pdf_path:

                QMessageBox.warning(
                    self,
                    "PDF Generation Failed",
                    "The PDF report generator did not return a file path."
                )

                return

            pdf_path = Path(pdf_path)

            if not pdf_path.is_file():

                QMessageBox.warning(
                    self,
                    "PDF Not Found",
                    f"PDF generation did not produce the expected file:\n"
                    f"{pdf_path}"
                )

                return

            QMessageBox.information(
                self,
                "PDF Generated Successfully",
                f"Evidence PDF report generated successfully.\n\n"
                f"Evidence ID: {evidence_id}\n\n"
                f"Saved at:\n{pdf_path}"
            )

            answer = QMessageBox.question(
                self,
                "Open PDF Report",
                "Would you like to open the generated PDF report?"
            )

            if answer == QMessageBox.StandardButton.Yes:

                QDesktopServices.openUrl(
                    QUrl.fromLocalFile(
                        str(pdf_path.resolve())
                    )
                )

        except Exception as error:

            QMessageBox.critical(
                self,
                "PDF Generation Error",
                f"Unable to generate the evidence PDF report.\n\n"
                f"Error: {error}"
            )