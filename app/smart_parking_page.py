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
    QScrollArea,
    QSizePolicy,
)

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap, QImage

from backend.parking_model import ParkingModel
from backend.parking_history import save_parking_result


class ParkingDetectionWorker(QThread):
    """Runs parking detection without blocking the interface."""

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
    """Displays the complete image without cropping."""

    def __init__(self):
        super().__init__()

        self.original_pixmap = None

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Fixed preview height prevents layout expansion.
        self.setFixedHeight(440)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.setMinimumWidth(200)

        self.setStyleSheet("""
            QLabel {
                background: #E8EDF4;
                border: 1px solid #D5DDE8;
                border-radius: 10px;
                color: #64748B;
                font-size: 14px;
                padding: 4px;
            }
        """)

        self.setText(
            "Upload a parking image to begin detection"
        )

    def set_image(self, pixmap):
        self.original_pixmap = pixmap
        self.update_preview()

    def update_preview(self):

        if self.original_pixmap is None:
            return

        available_size = self.contentsRect().size()

        if available_size.width() <= 0:
            return

        if available_size.height() <= 0:
            return

        # Fit the complete image inside the preview.
        # KeepAspectRatio prevents cropping or distortion.
        scaled = self.original_pixmap.scaled(
            available_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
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

        # Main layout

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scroll area

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.scroll_area.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }

            QScrollBar:vertical {
                background: #E8EDF4;
                width: 10px;
                margin: 2px;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical {
                background: #94A3B8;
                min-height: 35px;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical:hover {
                background: #64748B;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        # Content widget

        self.content_widget = QWidget()

        content_layout = QVBoxLayout(
            self.content_widget
        )

        content_layout.setContentsMargins(
            20, 16, 20, 20
        )

        content_layout.setSpacing(16)

        # Description

        description = QLabel(
            "AI-powered parking occupancy detection using your "
            "custom-trained YOLO model."
        )

        description.setWordWrap(True)

        description.setStyleSheet(
            "font-size: 14px; color: #64748B;"
        )

        content_layout.addWidget(description)

        # Statistics

        statistics_layout = QGridLayout()
        statistics_layout.setSpacing(12)

        self.total_value = self.create_stat_card(
            statistics_layout, 0, 0,
            "TOTAL SPACES", "0"
        )

        self.occupied_value = self.create_stat_card(
            statistics_layout, 0, 1,
            "OCCUPIED", "0"
        )

        self.available_value = self.create_stat_card(
            statistics_layout, 1, 0,
            "AVAILABLE", "0"
        )

        self.percentage_value = self.create_stat_card(
            statistics_layout, 1, 1,
            "OCCUPANCY", "0%"
        )

        content_layout.addLayout(statistics_layout)

        # Controls

        controls = QHBoxLayout()
        controls.setSpacing(12)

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

        self.detect_button = QPushButton(
            "Run Detection"
        )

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

        content_layout.addLayout(controls)

        # File information

        self.file_label = QLabel(
            "No image selected"
        )

        self.file_label.setWordWrap(True)

        self.file_label.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        content_layout.addWidget(self.file_label)

        # Image card

        image_card = QFrame()
        image_card.setObjectName("module_card")

        image_layout = QVBoxLayout(image_card)

        image_layout.setContentsMargins(
            12, 12, 12, 12
        )

        image_layout.setSpacing(12)

        image_heading = QLabel(
            "Parking Detection Result"
        )

        image_heading.setStyleSheet(
            "font-size: 16px;"
            "font-weight: bold;"
            "color: #172B4D;"
        )

        self.image_preview = ImagePreview()

        image_layout.addWidget(image_heading)
        image_layout.addWidget(self.image_preview)

        content_layout.addWidget(image_card)

        # Status

        self.status_label = QLabel(
            "Upload an image and select Run Detection."
        )

        self.status_label.setWordWrap(True)

        self.status_label.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        content_layout.addWidget(self.status_label)

        # Add scrollable content

        self.scroll_area.setWidget(
            self.content_widget
        )

        main_layout.addWidget(
            self.scroll_area
        )

    def create_stat_card(
        self, grid, row, column, title, value
    ):

        card = QFrame()
        card.setObjectName("module_card")

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            15, 14, 15, 14
        )

        title_label = QLabel(title)

        title_label.setStyleSheet(
            "font-size: 11px;"
            "color: #64748B;"
            "font-weight: bold;"
        )

        value_label = QLabel(value)

        value_label.setStyleSheet(
            "font-size: 25px;"
            "color: #14243A;"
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
                "The selected parking image could not be opened."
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

        if self.is_processing:
            return

        if not self.image_path:
            return

        self.is_processing = True

        self.detect_button.setEnabled(False)
        self.upload_button.setEnabled(False)

        self.detect_button.setText(
            "Processing..."
        )

        self.status_label.setText(
            "Loading model and detecting parking spaces..."
        )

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

            # Update statistics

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

            # Display complete annotated image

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

            # Update dashboard

            if self.stats_callback:
                self.stats_callback(result)

            # Save parking history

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

        self.is_processing = False

        self.detect_button.setText(
            "Run Detection"
        )

        self.upload_button.setEnabled(True)

        self.detect_button.setEnabled(
            self.image_path is not None
        )

        if self.worker is not None:
            self.worker.deleteLater()
            self.worker = None