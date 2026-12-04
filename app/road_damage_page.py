from pathlib import Path
from datetime import datetime

from app_paths import resource_path, data_path

from PySide6.QtCore import QObject, QThread, Signal, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QGroupBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
    QMessageBox
)

from backend.road_damage_detector import RoadDamageDetector
from backend.road_damage_video import RoadDamageVideoDetector
from backend.road_damage_history import RoadDamageHistory
from backend.cloudinary_manager import upload_image, upload_video


# Resource folder works in development and packaged EXE.
PROJECT_ROOT = resource_path("")


class RoadDamageWorker(QObject):
    completed = Signal(dict)
    failed = Signal(str)

    def __init__(self, operation, source_path):
        super().__init__()
        self.operation = operation
        self.source_path = source_path

    def run(self):
        try:
            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            # Writable output folder.
            output_folder = data_path("runs/road_damage")
            output_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            cloudinary_result = None
            cloudinary_error = None

            if self.operation == "image":

                output_path = (
                    output_folder
                    / f"annotated_image_{timestamp}.jpg"
                )

                # Bundled road damage model.
                model_path = resource_path(
                    Path("models")
                    / "road_damage"
                    / "road_damage.pt"
                )

                detector = RoadDamageDetector(
                    model_path=model_path,
                    confidence=0.40,
                    iou=0.50
                )

                result = detector.detect_image(
                    self.source_path,
                    save_path=output_path
                )

                # Upload annotated image.
                try:
                    cloudinary_result = upload_image(
                        result["saved_image"]
                    )
                except Exception as error:
                    cloudinary_error = (
                        f"{type(error).__name__}: {error}"
                    )

                history_manager = RoadDamageHistory()

                history_manager.save_record(
                    result,
                    cloudinary_image=cloudinary_result
                )

            elif self.operation == "video":

                output_path = (
                    output_folder
                    / f"annotated_video_{timestamp}.mp4"
                )

                detector = RoadDamageVideoDetector(
                    confidence=0.40,
                    iou=0.50
                )

                result = detector.detect_video(
                    self.source_path,
                    output_path=output_path
                )

                # Upload annotated video.
                try:
                    cloudinary_result = upload_video(
                        result["output_video"]
                    )
                except Exception as error:
                    cloudinary_error = (
                        f"{type(error).__name__}: {error}"
                    )

                history_manager = RoadDamageHistory()

                history_manager.save_record(
                    result,
                    cloudinary_video=cloudinary_result
                )

            else:
                raise ValueError("Unknown detection operation.")

            self.completed.emit({
                "operation": self.operation,
                "result": result,
                "cloudinary_uploaded": (
                    cloudinary_result is not None
                ),
                "cloudinary_error": cloudinary_error
            })

        except Exception as error:
            self.failed.emit(
                f"{type(error).__name__}: {error}"
            )


class RoadDamagePage(QWidget):

    def __init__(self):
        super().__init__()

        self.selected_image = None
        self.selected_video = None

        self.worker_thread = None
        self.worker = None

        self.build_interface()

    def build_interface(self):

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)

        description = QLabel(
            "Detect potholes and road damage from images "
            "and videos using the trained YOLO model."
        )
        description.setWordWrap(True)
        description.setStyleSheet(
            "font-size: 14px; color: #64748B;"
        )

        main_layout.addWidget(description)

        # Image detection section.
        image_group = QGroupBox("Road Damage Image Detection")
        image_layout = QVBoxLayout(image_group)

        image_row = QHBoxLayout()

        self.image_path_label = QLabel("No image selected")
        self.image_path_label.setWordWrap(True)

        self.image_browse_button = QPushButton("Choose Image")
        self.image_browse_button.clicked.connect(
            self.choose_image
        )

        self.image_detect_button = QPushButton(
            "Detect and Save Image Report"
        )
        self.image_detect_button.clicked.connect(
            self.detect_image
        )

        image_row.addWidget(self.image_path_label, 1)
        image_row.addWidget(self.image_browse_button)
        image_row.addWidget(self.image_detect_button)

        image_layout.addLayout(image_row)
        main_layout.addWidget(image_group)

        # Video detection section.
        video_group = QGroupBox("Road Damage Video Detection")
        video_layout = QVBoxLayout(video_group)

        video_row = QHBoxLayout()

        self.video_path_label = QLabel("No video selected")
        self.video_path_label.setWordWrap(True)

        self.video_browse_button = QPushButton("Choose Video")
        self.video_browse_button.clicked.connect(
            self.choose_video
        )

        self.video_detect_button = QPushButton(
            "Detect and Save Video Report"
        )
        self.video_detect_button.clicked.connect(
            self.detect_video
        )

        video_row.addWidget(self.video_path_label, 1)
        video_row.addWidget(self.video_browse_button)
        video_row.addWidget(self.video_detect_button)

        video_layout.addLayout(video_row)
        main_layout.addWidget(video_group)

        # Progress indicator.
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()

        main_layout.addWidget(self.progress)

        # Results section.
        results_group = QGroupBox("Detection Results")
        results_layout = QVBoxLayout(results_group)

        self.status_label = QLabel(
            "Select an image or video to begin."
        )
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet(
            "font-size: 14px; color: #64748B;"
        )

        results_layout.addWidget(self.status_label)

        self.image_preview = QLabel(
            "Annotated image preview will appear here."
        )
        self.image_preview.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.image_preview.setMinimumHeight(220)
        self.image_preview.setStyleSheet(
            """
            QLabel {
                background: white;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                color: #64748B;
                padding: 10px;
            }
            """
        )

        results_layout.addWidget(self.image_preview)

        self.detection_table = QTableWidget(0, 4)
        self.detection_table.setHorizontalHeaderLabels([
            "Frame",
            "Damage Type",
            "Confidence",
            "Bounding Box"
        ])

        self.detection_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.detection_table.setMinimumHeight(180)
        results_layout.addWidget(self.detection_table)

        main_layout.addWidget(results_group, 1)

        self.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                margin-top: 10px;
                padding: 12px;
                font-weight: bold;
                color: #172B4D;
            }

            QPushButton {
                background: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 9px 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #1D4ED8;
            }

            QPushButton:disabled {
                background: #94A3B8;
            }

            QTableWidget {
                background: white;
                border: 1px solid #E2E8F0;
                gridline-color: #E2E8F0;
            }
        """)

    def choose_image(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Road Image",
            str(PROJECT_ROOT),
            "Images (*.jpg *.jpeg *.png *.bmp *.webp)"
        )

        if file_path:
            self.selected_image = file_path
            self.image_path_label.setText(file_path)

    def choose_video(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Road Video",
            str(PROJECT_ROOT),
            "Videos (*.mp4 *.avi *.mov *.mkv)"
        )

        if file_path:
            self.selected_video = file_path
            self.video_path_label.setText(file_path)

    def detect_image(self):

        if not self.selected_image:
            QMessageBox.warning(
                self,
                "Image Required",
                "Please select a road image first."
            )
            return

        self.start_detection(
            "image",
            self.selected_image
        )

    def detect_video(self):

        if not self.selected_video:
            QMessageBox.warning(
                self,
                "Video Required",
                "Please select a road video first."
            )
            return

        self.start_detection(
            "video",
            self.selected_video
        )

    def start_detection(self, operation, source_path):

        if (
            self.worker_thread is not None
            and self.worker_thread.isRunning()
        ):
            return

        self.set_busy(True)

        self.status_label.setText(
            "Processing started. Please wait..."
        )

        self.detection_table.setRowCount(0)

        self.worker_thread = QThread(self)

        self.worker = RoadDamageWorker(
            operation,
            source_path
        )

        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(
            self.worker.run
        )

        self.worker.completed.connect(
            self.show_results
        )

        self.worker.failed.connect(
            self.show_error
        )

        self.worker.completed.connect(
            self.worker_thread.quit
        )

        self.worker.failed.connect(
            self.worker_thread.quit
        )

        self.worker_thread.finished.connect(
            self.worker.deleteLater
        )

        self.worker_thread.finished.connect(
            self.worker_thread.deleteLater
        )

        self.worker_thread.finished.connect(
            self.detection_finished
        )

        self.worker_thread.start()

    def set_busy(self, busy):

        self.image_browse_button.setEnabled(not busy)
        self.image_detect_button.setEnabled(not busy)

        self.video_browse_button.setEnabled(not busy)
        self.video_detect_button.setEnabled(not busy)

        if busy:
            self.progress.show()
        else:
            self.progress.hide()

    def detection_finished(self):

        self.set_busy(False)

        self.worker = None
        self.worker_thread = None

    def show_results(self, data):

        result = data["result"]
        operation = data["operation"]

        if operation == "image":

            total = result["total_detections"]

            self.status_label.setText(
                f"Image detection completed. "
                f"Total road damage detections: {total}"
            )

            image_path = result.get("saved_image")

            if image_path:
                pixmap = QPixmap(image_path)

                if not pixmap.isNull():
                    self.image_preview.setPixmap(
                        pixmap.scaled(
                            self.image_preview.size(),
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation
                        )
                    )

            entries = [
                (None, item)
                for item in result["detections"]
            ]

        else:

            self.status_label.setText(
                f"Video detection completed. "
                f"Frames processed: {result['frames_processed']} | "
                f"Total frame detections: {result['total_detections']} | "
                f"Frames with detections: "
                f"{result['frames_with_detections']}\n"
                f"Annotated video: {result['output_video']}\n"
                "Note: Video detections are counted across frames, "
                "not as unique potholes."
            )

            self.image_preview.setPixmap(QPixmap())
            self.image_preview.setText(
                "Video processing completed. "
                "See the annotated video path above."
            )

            entries = []

            for frame_record in result["detection_records"]:
                for item in frame_record["detections"]:
                    entries.append((
                        frame_record["frame"],
                        item
                    ))

        # Display at most 300 detection rows.
        display_entries = entries[:300]

        self.detection_table.setRowCount(
            len(display_entries)
        )

        for row, (frame, item) in enumerate(display_entries):

            frame_text = (
                str(frame) if frame is not None else "-"
            )

            box = item.get("box", [])

            box_text = ", ".join(
                str(round(value, 2))
                for value in box
            )

            values = [
                frame_text,
                str(item.get("class", "unknown")),
                f"{item.get('confidence', 0):.3f}",
                box_text
            ]

            for column, value in enumerate(values):
                self.detection_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(value)
                )

        if len(entries) > 300:
            self.status_label.setText(
                self.status_label.text()
                + "\nShowing the first 300 detections."
            )

        if data["cloudinary_uploaded"]:

            self.status_label.setText(
                self.status_label.text()
                + "\nCloudinary upload successful. "
                "Report saved locally and queued for Firebase sync."
            )

        else:

            self.status_label.setText(
                self.status_label.text()
                + "\nReport saved locally. "
                "Cloudinary upload failed: "
                + str(data["cloudinary_error"])
                + "\nThe report remains available locally."
            )

        self.status_label.setStyleSheet(
            "font-size: 14px; color: #15803D;"
            if data["cloudinary_uploaded"]
            else "font-size: 14px; color: #B45309;"
        )

    def show_error(self, error_message):

        self.status_label.setText(
            "Road damage processing failed."
        )

        self.status_label.setStyleSheet(
            "font-size: 14px; color: #DC2626;"
        )

        QMessageBox.critical(
            self,
            "Road Damage Error",
            error_message
        )