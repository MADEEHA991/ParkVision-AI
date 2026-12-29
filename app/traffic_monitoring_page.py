import cv2
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFileDialog, QFrame, QMessageBox,
    QProgressBar, QGridLayout, QSizePolicy,
    QScrollArea
)

from backend.traffic_detector import TrafficDetector
from backend.traffic_history import save_traffic_result


class TrafficWorker(QThread):

    frame_updated = Signal(object)
    stats_updated = Signal(dict)
    progress_updated = Signal(int)
    finished_processing = Signal(dict)
    error_occurred = Signal(str)

    def __init__(self, video_path):
        super().__init__()

        self.video_path = video_path
        self.running = True

    def stop(self):
        self.running = False

    def run(self):

        cap = None

        try:
            detector = TrafficDetector()
            cap = cv2.VideoCapture(self.video_path)

            if not cap.isOpened():
                raise ValueError(
                    "Unable to open the selected video."
                )

            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(
                cap.get(cv2.CAP_PROP_FRAME_COUNT)
            )

            if fps <= 0:
                fps = 25

            duration = (
                total_frames / fps
                if total_frames > 0 else 0
            )

            frame_number = 0
            sampled_frames = 0
            frame_vehicle_total = 0

            while self.running:

                success, frame = cap.read()

                if not success:
                    break

                frame_number += 1

                if frame_number % 2 != 0:
                    continue

                result = detector.process_frame(frame)

                annotated = result["annotated_frame"]

                self.frame_updated.emit(annotated)

                sampled_frames += 1
                frame_vehicle_total += len(
                    result["detections"]
                )

                self.stats_updated.emit({
                    "vehicle_counts": result["vehicle_counts"],
                    "total_vehicles": result["total_vehicles"],
                    "frame_vehicles": len(
                        result["detections"]
                    ),
                })

                if total_frames > 0:

                    progress = int(
                        frame_number / total_frames * 100
                    )

                    self.progress_updated.emit(
                        min(progress, 100)
                    )

            if not self.running:
                return

            counts = detector.vehicle_counts.copy()
            total = sum(counts.values())

            average_vehicles = (
                frame_vehicle_total / sampled_frames
                if sampled_frames else 0
            )

            if average_vehicles < 3:
                density = "Low"
                congestion = "Low"

            elif average_vehicles < 8:
                density = "Medium"
                congestion = "Moderate"

            else:
                density = "High"
                congestion = "High"

            summary = {
                "vehicle_counts": counts,
                "total_vehicles": total,
                "density": density,
                "congestion": congestion,
                "duration_seconds": duration,
                "average_vehicles_per_sampled_frame": round(
                    average_vehicles, 2
                ),
            }

            self.finished_processing.emit(summary)

        except Exception as error:

            self.error_occurred.emit(str(error))

        finally:

            if cap is not None:
                cap.release()


class TrafficMonitoringPage(QWidget):

    def __init__(self):

        super().__init__()

        self.video_path = None
        self.worker = None
        self.latest_summary = None
        self.current_pixmap = None

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F6FA;
                color: #202938;
                font-family: Segoe UI;
                font-size: 10pt;
            }

            QFrame#card {
                background-color: white;
                border: 1px solid #E2E7EF;
                border-radius: 10px;
            }

            QLabel#heading {
                font-size: 22pt;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#metric {
                font-size: 23pt;
                font-weight: bold;
                color: #1769AA;
            }

            QLabel#metric_title {
                font-size: 10pt;
                color: #64748B;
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

            QPushButton:disabled {
                background-color: #AAB8C5;
            }

            QProgressBar {
                border: 1px solid #D6DEE8;
                border-radius: 5px;
                height: 15px;
                text-align: center;
                background-color: white;
            }

            QProgressBar::chunk {
                background-color: #1769AA;
                border-radius: 4px;
            }

            QScrollArea {
                border: none;
                background-color: #F4F6FA;
            }
        """)

        self.build_ui()

    def build_ui(self):

        # Main outer layout

        outer_layout = QVBoxLayout(self)

        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        # Scroll area

        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.content_widget = QWidget()

        main_layout = QVBoxLayout(self.content_widget)

        main_layout.setContentsMargins(
            20, 16, 20, 16
        )

        main_layout.setSpacing(14)

        # Heading

        heading = QLabel("Traffic Monitoring")
        heading.setObjectName("heading")

        description = QLabel(
            "AI-powered vehicle detection, tracking and traffic analysis"
        )

        main_layout.addWidget(heading)
        main_layout.addWidget(description)

        # Video controls

        controls_card = QFrame()
        controls_card.setObjectName("card")

        controls_layout = QHBoxLayout(controls_card)

        controls_layout.setContentsMargins(
            16, 12, 16, 12
        )

        controls_layout.setSpacing(10)

        self.video_label = QLabel("No video selected")

        self.video_label.setMinimumWidth(150)
        self.video_label.setWordWrap(True)

        self.upload_button = QPushButton("Upload Video")
        self.upload_button.clicked.connect(
            self.select_video
        )

        self.start_button = QPushButton("Start Analysis")
        self.start_button.setEnabled(False)

        self.start_button.clicked.connect(
            self.start_analysis
        )

        self.stop_button = QPushButton("Stop")
        self.stop_button.setEnabled(False)

        self.stop_button.clicked.connect(
            self.stop_analysis
        )

        controls_layout.addWidget(
            self.video_label, 1
        )

        controls_layout.addWidget(self.upload_button)
        controls_layout.addWidget(self.start_button)
        controls_layout.addWidget(self.stop_button)

        main_layout.addWidget(controls_card)

        # LARGE VIDEO PREVIEW CARD

        preview_card = QFrame()

        preview_card.setObjectName("card")

        preview_card.setMinimumHeight(560)

        preview_layout = QVBoxLayout(preview_card)

        preview_layout.setContentsMargins(
            14, 14, 14, 14
        )

        preview_layout.setSpacing(10)

        preview_title = QLabel(
            "Vehicle Detection Preview"
        )

        preview_title.setStyleSheet("""
            font-size: 14pt;
            font-weight: bold;
            color: #172B4D;
        """)

        self.preview = QLabel(
            "Upload a video to begin analysis"
        )

        self.preview.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.preview.setMinimumSize(400, 480)

        self.preview.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        self.preview.setStyleSheet("""
            QLabel {
                background-color: #17212F;
                color: white;
                border-radius: 6px;
            }
        """)

        preview_layout.addWidget(preview_title)
        preview_layout.addWidget(self.preview, 1)

        main_layout.addWidget(preview_card, 1)

        # VEHICLE STATISTICS

        stats_title = QLabel("Vehicle Statistics")

        stats_title.setStyleSheet("""
            font-size: 14pt;
            font-weight: bold;
            color: #172B4D;
        """)

        main_layout.addWidget(stats_title)

        stats_grid = QGridLayout()

        stats_grid.setSpacing(10)

        self.metric_labels = {}

        metrics = [
            ("Cars", "car"),
            ("Buses", "bus"),
            ("Trucks", "truck"),
            ("Motorcycles", "motorcycle"),
            ("Total Vehicles", "total"),
        ]

        for index, (title, key) in enumerate(metrics):

            card = QFrame()

            card.setObjectName("card")
            card.setMinimumHeight(90)

            layout = QVBoxLayout(card)

            layout.setContentsMargins(
                12, 10, 12, 10
            )

            title_label = QLabel(title)
            title_label.setObjectName("metric_title")

            value_label = QLabel("0")
            value_label.setObjectName("metric")

            layout.addWidget(title_label)
            layout.addWidget(value_label)

            self.metric_labels[key] = value_label

            stats_grid.addWidget(
                card, 0, index
            )

        main_layout.addLayout(stats_grid)

        # TRAFFIC STATUS

        status_title = QLabel("Traffic Status")

        status_title.setStyleSheet("""
            font-size: 14pt;
            font-weight: bold;
            color: #172B4D;
        """)

        main_layout.addWidget(status_title)

        status_card = QFrame()
        status_card.setObjectName("card")

        status_layout = QHBoxLayout(status_card)

        status_layout.setContentsMargins(
            16, 14, 16, 14
        )

        self.density_label = QLabel(
            "Traffic Density: Not analysed"
        )

        self.congestion_label = QLabel(
            "Congestion: Not analysed"
        )

        status_layout.addWidget(self.density_label)
        status_layout.addWidget(self.congestion_label)

        main_layout.addWidget(status_card)

        # ANALYSIS PROGRESS

        progress_title = QLabel("Analysis Progress")

        progress_title.setStyleSheet("""
            font-size: 12pt;
            font-weight: bold;
        """)

        main_layout.addWidget(progress_title)

        self.progress = QProgressBar()

        self.progress.setValue(0)

        main_layout.addWidget(self.progress)

        self.status_label = QLabel("Ready")

        main_layout.addWidget(self.status_label)

        # SAVE REPORT

        self.save_button = QPushButton(
            "Save Traffic Report"
        )

        self.save_button.setEnabled(False)

        self.save_button.clicked.connect(
            self.save_report
        )

        main_layout.addWidget(
            self.save_button,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        main_layout.addStretch(1)

        # Add content to scroll area

        self.scroll_area.setWidget(
            self.content_widget
        )

        outer_layout.addWidget(
            self.scroll_area
        )

    # SELECT VIDEO

    def select_video(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Traffic Video",
            "",
            "Video Files (*.mp4 *.avi *.mov *.mkv)"
        )

        if not path:
            return

        self.video_path = path

        self.video_label.setText(
            Path(path).name
        )

        self.start_button.setEnabled(True)
        self.save_button.setEnabled(False)

        self.latest_summary = None
        self.current_pixmap = None

        self.progress.setValue(0)

        self.preview.clear()

        self.preview.setText(
            "Ready to analyse selected video"
        )

        for label in self.metric_labels.values():
            label.setText("0")

        self.density_label.setText(
            "Traffic Density: Not analysed"
        )

        self.congestion_label.setText(
            "Congestion: Not analysed"
        )

        self.status_label.setText(
            "Video selected successfully"
        )

    # START ANALYSIS

    def start_analysis(self):

        if not self.video_path:
            return

        self.start_button.setEnabled(False)
        self.upload_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.save_button.setEnabled(False)

        self.progress.setValue(0)

        self.status_label.setText(
            "Analysing video..."
        )

        for label in self.metric_labels.values():
            label.setText("0")

        self.density_label.setText(
            "Traffic Density: Analysing"
        )

        self.congestion_label.setText(
            "Congestion: Analysing"
        )

        self.current_pixmap = None

        self.preview.clear()

        self.preview.setText(
            "Processing video..."
        )

        self.worker = TrafficWorker(
            self.video_path
        )

        self.worker.frame_updated.connect(
            self.update_preview
        )

        self.worker.stats_updated.connect(
            self.update_statistics
        )

        self.worker.progress_updated.connect(
            self.progress.setValue
        )

        self.worker.finished_processing.connect(
            self.analysis_finished
        )

        self.worker.error_occurred.connect(
            self.analysis_error
        )

        self.worker.start()

    # UPDATE VIDEO PREVIEW

    def update_preview(self, frame):

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        height, width, channels = rgb.shape

        bytes_per_line = channels * width

        image = QImage(
            rgb.data,
            width,
            height,
            bytes_per_line,
            QImage.Format.Format_RGB888
        ).copy()

        self.current_pixmap = QPixmap.fromImage(
            image
        )

        self.scale_preview()

    # SCALE VIDEO TO AVAILABLE PREVIEW AREA

    def scale_preview(self):

        if self.current_pixmap is None:
            return

        available_size = (
            self.preview.contentsRect().size()
        )

        if (
            available_size.width() <= 0
            or available_size.height() <= 0
        ):
            return

        scaled_pixmap = self.current_pixmap.scaled(
            available_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.preview.setPixmap(
            scaled_pixmap
        )

    # HANDLE WINDOW RESIZING

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.scale_preview()

    # UPDATE VEHICLE STATISTICS

    def update_statistics(self, stats):

        counts = stats["vehicle_counts"]

        for key in (
            "car",
            "bus",
            "truck",
            "motorcycle"
        ):

            self.metric_labels[key].setText(
                str(counts.get(key, 0))
            )

        self.metric_labels["total"].setText(
            str(stats["total_vehicles"])
        )

    # ANALYSIS COMPLETED

    def analysis_finished(self, summary):

        self.latest_summary = summary

        counts = summary["vehicle_counts"]

        for key in (
            "car",
            "bus",
            "truck",
            "motorcycle"
        ):

            self.metric_labels[key].setText(
                str(counts.get(key, 0))
            )

        self.metric_labels["total"].setText(
            str(summary["total_vehicles"])
        )

        self.density_label.setText(
            f"Traffic Density: {summary['density']}"
        )

        self.congestion_label.setText(
            f"Congestion: {summary['congestion']}"
        )

        self.progress.setValue(100)

        self.status_label.setText(
            "Traffic analysis completed successfully"
        )

        self.start_button.setEnabled(True)
        self.upload_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.save_button.setEnabled(True)

    # ANALYSIS ERROR

    def analysis_error(self, message):

        self.status_label.setText(
            "Analysis failed"
        )

        self.start_button.setEnabled(True)
        self.upload_button.setEnabled(True)
        self.stop_button.setEnabled(False)

        QMessageBox.critical(
            self,
            "Traffic Analysis Error",
            message
        )

    # STOP ANALYSIS

    def stop_analysis(self):

        if self.worker and self.worker.isRunning():

            self.worker.stop()

            self.status_label.setText(
                "Stopping analysis..."
            )

        self.stop_button.setEnabled(False)

    # SAVE TRAFFIC REPORT

    def save_report(self):

        if (
            not self.latest_summary
            or not self.video_path
        ):
            return

        try:

            summary = self.latest_summary

            save_traffic_result(
                video_name=self.video_path,
                vehicle_counts=summary["vehicle_counts"],
                total_vehicles=summary["total_vehicles"],
                density=summary["density"],
                congestion=summary["congestion"],
                duration_seconds=summary["duration_seconds"]
            )

            self.save_button.setEnabled(False)

            self.status_label.setText(
                "Traffic report saved successfully"
            )

            QMessageBox.information(
                self,
                "Report Saved",
                "Traffic monitoring results saved successfully."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Save Error",
                str(error)
            )