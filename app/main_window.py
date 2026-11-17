import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QStackedWidget,
    QGridLayout,
)

from app.smart_parking_page import SmartParkingPage
from app.parking_history_page import ParkingHistoryPage
from app.traffic_monitoring_page import TrafficMonitoringPage
from app.traffic_history_page import TrafficHistoryPage
from app.road_damage_page import RoadDamagePage
from app.road_repair_page import RoadRepairPage


class ParkVisionWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("ParkVision-AI | Smart City Management")
        self.setMinimumSize(1100, 700)
        self.resize(1350, 820)

        self.pages = {}
        self.nav_buttons = {}
        self.dashboard_values = {}

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: #F3F6FA;
                color: #1E293B;
                font-family: Segoe UI;
            }

            QFrame#sidebar {
                background: #14243A;
                border: none;
            }

            QLabel#brand {
                color: white;
                font-size: 24px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #91A5BD;
                font-size: 10px;
            }

            QPushButton#nav {
                color: #D5DFEC;
                background: transparent;
                border: none;
                border-radius: 7px;
                padding: 13px;
                text-align: left;
                font-size: 14px;
            }

            QPushButton#nav:hover {
                background: #29415F;
            }

            QPushButton#nav:checked {
                background: #2563EB;
                color: white;
                font-weight: bold;
            }

            QLabel#heading {
                font-size: 27px;
                font-weight: bold;
                color: #172B4D;
            }

            QFrame#card, QFrame#module_card {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }

            QLabel#card_title {
                color: #64748B;
                font-size: 12px;
            }

            QLabel#card_value {
                color: #14243A;
                font-size: 29px;
                font-weight: bold;
            }
        """)

        self.build_interface()

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(16, 25, 16, 20)
        side_layout.setSpacing(10)

        brand = QLabel("ParkVision-AI")
        brand.setObjectName("brand")
        side_layout.addWidget(brand)

        subtitle = QLabel("SMART CITY MANAGEMENT")
        subtitle.setObjectName("subtitle")
        side_layout.addWidget(subtitle)

        side_layout.addSpacing(25)

        modules = [
            "Dashboard",
            "Smart Parking",
            "Parking History",
            "Traffic Monitoring",
            "Traffic History",
            "Road Damage Detection",
            "Road Repair Tracking",
            "Predictive Analytics",
            "Interactive Map",
            "AI Assistant"
        ]

        for name in modules:

            button = QPushButton(name)
            button.setObjectName("nav")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, n=name: self.navigate(n)
            )

            side_layout.addWidget(button)
            self.nav_buttons[name] = button

        side_layout.addStretch()

        version = QLabel("ParkVision-AI Desktop")
        version.setStyleSheet(
            "color: #91A5BD; font-size: 11px;"
        )
        side_layout.addWidget(version)

        # Main content

        content = QWidget()

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 25, 30, 25)
        content_layout.setSpacing(20)

        self.heading = QLabel("Dashboard")
        self.heading.setObjectName("heading")
        content_layout.addWidget(self.heading)

        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack)

        # Create application pages

        for name in modules:

            if name == "Dashboard":

                page = self.create_dashboard()

            elif name == "Smart Parking":

                page = SmartParkingPage(
                    stats_callback=self.update_dashboard_stats
                )

            elif name == "Parking History":

                page = ParkingHistoryPage()

            elif name == "Traffic Monitoring":

                page = TrafficMonitoringPage()

            elif name == "Traffic History":

                page = TrafficHistoryPage()

            elif name == "Road Damage Detection":

                page = RoadDamagePage()

            elif name == "Road Repair Tracking":

                page = RoadRepairPage()

            else:

                page = self.create_module_page(name)

            self.pages[name] = page
            self.stack.addWidget(page)

        root.addWidget(sidebar)
        root.addWidget(content)

        self.navigate("Dashboard")

    def create_dashboard(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(22)

        welcome = QLabel(
            "Welcome to ParkVision-AI\n"
            "Intelligent parking, traffic and road management."
        )

        welcome.setStyleSheet(
            "font-size: 16px; color: #64748B; padding: 5px;"
        )

        layout.addWidget(welcome)

        grid = QGridLayout()
        grid.setSpacing(15)

        statistics = [
            ("TOTAL PARKING SPACES", "total"),
            ("OCCUPIED SPACES", "occupied"),
            ("AVAILABLE SPACES", "available"),
            ("OCCUPANCY", "percentage")
        ]

        for index, (title, key) in enumerate(statistics):

            card = QFrame()
            card.setObjectName("card")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 22, 20, 22)

            title_label = QLabel(title)
            title_label.setObjectName("card_title")

            value_label = QLabel(
                "0%" if key == "percentage" else "0"
            )
            value_label.setObjectName("card_value")

            card_layout.addWidget(title_label)
            card_layout.addWidget(value_label)

            self.dashboard_values[key] = value_label

            grid.addWidget(card, index // 2, index % 2)

        layout.addLayout(grid)

        heading = QLabel("Project Modules")
        heading.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        layout.addWidget(heading)

        description = QLabel(
            "Select a module from the navigation panel "
            "to access its functionality."
        )

        description.setStyleSheet("color: #64748B;")
        layout.addWidget(description)

        layout.addStretch()

        return page

    def update_dashboard_stats(self, result):

        self.dashboard_values["total"].setText(
            str(result["total"])
        )

        self.dashboard_values["occupied"].setText(
            str(result["occupied"])
        )

        self.dashboard_values["available"].setText(
            str(result["available"])
        )

        self.dashboard_values["percentage"].setText(
            f'{result["occupancy_percentage"]}%'
        )

    def create_module_page(self, name):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel(name)
        title.setStyleSheet(
            "font-size: 23px; font-weight: bold; color: #172B4D;"
        )

        description = QLabel(
            "This module will be implemented and connected "
            "to the ParkVision-AI backend."
        )

        description.setStyleSheet(
            "font-size: 15px; color: #64748B;"
        )

        description.setWordWrap(True)

        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(description)
        layout.addStretch()

        return page

    def navigate(self, name):

        self.heading.setText(name)

        for module, button in self.nav_buttons.items():
            button.setChecked(module == name)

        self.stack.setCurrentWidget(self.pages[name])


def main():

    app = QApplication(sys.argv)
    app.setApplicationName("ParkVision-AI")

    window = ParkVisionWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()