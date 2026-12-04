import sys
from PySide6.QtWidgets import QApplication

from app.main_window import ParkVisionWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ParkVision-AI")

    window = ParkVisionWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()