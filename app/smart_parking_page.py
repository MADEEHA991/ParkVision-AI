import cv2

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame,
    QFileDialog,
    QMessageBox,
)

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap, QImage

from backend.parking_model import ParkingModel
from backend.parking_history import save_parking_result


class ParkingDetectionWorker(QThread):
    """Runs parking detection without blocking the desktop interface."""

    detection_completed = Signal(object, object, str)
    detection_failed = Signal(str)

    def __init__(self, detector, image_path):
        super().__init__()

        self.detector = detector
        self.image_path = image_path

    def run(self):
        try:
            detector = self.detector

            if detector is None:
                detector = ParkingModel()

            image = cv2.imread(self.image_path)

            if image is None:
                raise ValueError(
                    "Unable to read the selected parking image."
                )

            result = detector.detect(image)

            self.detection_completed.emit(
                result,
                detector,
                self.image_path
            )

        except Exception as error:
            self.detection_failed.emit(str(error))


class ImagePreview(QLabel):

    def __init__(self):
        super().__init__()

        self.original_pixmap = None

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(400)

        self.setStyleSheet("""
            background: #E8EDF4;
            border: 1px solid #D5DDE8;
            border-radius: 10px;
            color: #64748B;
            font-size: 14px;
        """)

        self.setText("Upload a parking image to begin detection")

    def set_image(self, pixmap):
        self.original_pixmap = pixmap
        self.update_preview()

    def update_preview(self):

        if self.original_pixmap is None:
            return

        scaled = self.original_pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.setPixmap(scaled)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_preview()


class SmartParkingPage(QWidget):

    def __init__(self, stats_callback=None):
        super().__init__()

        self.stats_callback = stats_callback
        self.detector = None
        self.image_path = None

        self.is_processing = False
        self.worker = None

        self.build_interface()

    def build_interface(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)

        description = QLabel(
            "AI-powered parking occupancy detection using your "
            "custom-trained YOLO model."
        )

        description.setWordWrap(True)
        description.setStyleSheet(
            "font-size: 14px; color: #64748B;"
        )

        main_layout.addWidget(description)

        # Statistics cards

        statistics_layout = QGridLayout()
        statistics_layout.setSpacing(12)

        self.total_value = self.create_stat_card(
            statistics_layout, 0, 0, "TOTAL SPACES", "0"
        )

        self.occupied_value = self.create_stat_card(
            statistics_layout, 0, 1, "OCCUPIED", "0"
        )

        self.available_value = self.create_stat_card(
            statistics_layout, 1, 0, "AVAILABLE", "0"
        )

        self.percentage_value = self.create_stat_card(
            statistics_layout, 1, 1, "OCCUPANCY", "0%"
        )

        main_layout.addLayout(statistics_layout)

        # Image controls

        controls = QHBoxLayout()

        self.upload_button = QPushButton(
            "Upload Parking Image"
        )

        self.upload_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.upload_button.setStyleSheet("""
            QPushButton {
                background: #2563EB;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 12px 18px;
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

        self.detect_button = QPushButton("Run Detection")

        self.detect_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.detect_button.setEnabled(False)

        self.detect_button.setStyleSheet("""
            QPushButton {
                background: #14243A;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 12px 18px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #29415F;
            }

            QPushButton:disabled {
                background: #94A3B8;
            }
        """)

        self.upload_button.clicked.connect(
            self.upload_image
        )

        self.detect_button.clicked.connect(
            self.run_detection
        )

        controls.addWidget(self.upload_button)
        controls.addWidget(self.detect_button)
        controls.addStretch()

        main_layout.addLayout(controls)

        self.file_label = QLabel("No image selected")

        self.file_label.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        main_layout.addWidget(self.file_label)

        # Detection image

        image_card = QFrame()
        image_card.setObjectName("module_card")

        image_layout = QVBoxLayout(image_card)
        image_layout.setContentsMargins(12, 12, 12, 12)

        image_heading = QLabel("Parking Detection Result")

        image_heading.setStyleSheet(
            "font-size: 16px; "
            "font-weight: bold; "
            "color: #172B4D;"
        )

        self.image_preview = ImagePreview()

        image_layout.addWidget(image_heading)
        image_layout.addWidget(self.image_preview)

        main_layout.addWidget(image_card, 1)

        self.status_label = QLabel(
            "Upload an image and select Run Detection."
        )

        self.status_label.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        main_layout.addWidget(self.status_label)

    def create_stat_card(
        self, grid, row, column, title, value
    ):

        card = QFrame()
        card.setObjectName("module_card")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 14, 15, 14)

        title_label = QLabel(title)

        title_label.setStyleSheet(
            "font-size: 11px; "
            "color: #64748B; "
            "font-weight: bold;"
        )

        value_label = QLabel(value)

        value_label.setStyleSheet(
            "font-size: 25px; "
            "color: #14243A; "
            "font-weight: bold;"
        )

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        grid.addWidget(card, row, column)

        return value_label

    def upload_image(self):

        if self.is_processing:
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Parking Image",
            "",
            "Images (*.jpg *.jpeg *.png *.bmp)"
        )

        if not file_path:
            return

        image = cv2.imread(file_path)

        if image is None:
            QMessageBox.warning(
                self,
                "Invalid Image",
                "The selected image could not be opened."
            )
            return

        self.image_path = file_path

        height, width, channels = image.shape

        rgb_image = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB
        )

        qimage = QImage(
            rgb_image.data,
            width,
            height,
            channels * width,
            QImage.Format.Format_RGB888
        ).copy()

        self.image_preview.set_image(
            QPixmap.fromImage(qimage)
        )

        self.file_label.setText(
            f"Selected image: {file_path}"
        )

        self.detect_button.setEnabled(True)

        self.status_label.setText(
            "Image loaded successfully. Ready for detection."
        )

    def run_detection(self):

        # Reject another request while one is running.

        if self.is_processing:
            return

        if not self.image_path:
            return

        # Lock controls immediately.

        self.is_processing = True

        self.detect_button.setEnabled(False)
        self.upload_button.setEnabled(False)
        self.detect_button.setText("Processing...")

        self.status_label.setText(
            "Loading model and detecting parking spaces..."
        )

        # Start background detection.

        self.worker = ParkingDetectionWorker(
            self.detector,
            self.image_path
        )

        self.worker.detection_completed.connect(
            self.on_detection_completed
        )

        self.worker.detection_failed.connect(
            self.on_detection_failed
        )

        self.worker.finished.connect(
            self.on_worker_finished
        )

        self.worker.start()

    def on_detection_completed(
        self, result, detector, image_path
    ):

        self.detector = detector

        try:
            # Update parking statistics.

            self.total_value.setText(
                str(result["total"])
            )

            self.occupied_value.setText(
                str(result["occupied"])
            )

            self.available_value.setText(
                str(result["available"])
            )

            self.percentage_value.setText(
                f'{result["occupancy_percentage"]}%'
            )

            # Display annotated image.

            annotated = result["annotated_image"]

            height, width, channels = annotated.shape

            rgb_image = cv2.cvtColor(
                annotated,
                cv2.COLOR_BGR2RGB
            )

            qimage = QImage(
                rgb_image.data,
                width,
                height,
                channels * width,
                QImage.Format.Format_RGB888
            ).copy()

            self.image_preview.set_image(
                QPixmap.fromImage(qimage)
            )

            # Update main dashboard.

            if self.stats_callback:
                self.stats_callback(result)

            # Save detection history.

            try:
                saved_record = save_parking_result(
                    result,
                    image_path
                )

                self.status_label.setText(
                    "Detection completed successfully. "
                    "Parking history saved."
                )

                print(
                    "Parking history saved:",
                    saved_record
                )

            except Exception as history_error:

                self.status_label.setText(
                    "Detection completed, but history "
                    "could not be saved."
                )

                QMessageBox.warning(
                    self,
                    "History Saving Error",
                    str(history_error)
                )

        except Exception as error:

            self.status_label.setText(
                "Detection completed, but the result "
                "could not be displayed."
            )

            QMessageBox.critical(
                self,
                "Display Error",
                str(error)
            )

    def on_detection_failed(self, error):

        self.status_label.setText(
            "Detection failed. Please check the model and image."
        )

        QMessageBox.critical(
            self,
            "Parking Detection Error",
            error
        )

    def on_worker_finished(self):

        # Restore controls only after the worker has stopped.

        self.is_processing = False

        self.detect_button.setText("Run Detection")

        self.upload_button.setEnabled(True)

        self.detect_button.setEnabled(
            self.image_path is not None
        )

        if self.worker is not None:
            self.worker.deleteLater()
            self.worker = None