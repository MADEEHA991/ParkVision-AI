ParkVision-AI

AI-Powered Smart City Management System

ParkVision-AI is an AI-powered Windows desktop application designed to support smarter city management using Artificial Intelligence, Computer Vision, and Data Analytics.

The platform integrates smart parking, traffic monitoring, road damage detection, road repair tracking, predictive analytics, interactive maps, and an AI assistant into a unified desktop application.

Its goal is to support efficient urban monitoring, infrastructure management, and data-driven decision-making.

---

Key Features

1. Smart Parking Availability

- Detects vehicles in parking areas using YOLO object detection.
- Monitors occupied and available parking spaces.
- Displays parking availability information.
- Maintains parking history.

2. Traffic Monitoring

- Detects and counts vehicles from traffic videos.
- Identifies cars, buses, trucks, and motorcycles.
- Estimates traffic density and congestion levels.
- Stores traffic monitoring history.

3. Road Damage Detection

- Detects road damage, including potholes and cracks.
- Supports road image and video analysis.
- Generates annotated detection results.
- Saves detection reports for further review.

4. Road Repair Tracking

- Maintains road repair records.
- Supports repair team assignment.
- Tracks repair progress and status.
- Stores repair remarks and supporting evidence.
- Generates PDF reports.

5. Predictive Analytics

- Analyzes stored parking, traffic, and road-related information.
- Presents analytical insights through the application dashboard.
- Supports data-driven smart-city monitoring.

6. Interactive Map

- Displays parking, traffic, and road damage information on an interactive map.
- Provides category-based location filters.
- Displays historical record counts.
- Supports map navigation and marker information.

7. AI Assistant

- Provides an assistant interface for querying application information.
- Helps users explore parking, traffic, and road repair data.

---

Technology Stack

Category| Technologies
Programming Language| Python
Desktop Interface| PySide6
Object Detection| YOLO, Ultralytics
Image Processing| OpenCV
Deep Learning| PyTorch
Data Analysis| Pandas, NumPy
Local Database| SQLite
Cloud Database| Firebase Firestore
Cloud Media Storage| Cloudinary
Interactive Maps| Folium, Qt WebEngine
PDF Reports| ReportLab
Application Packaging| PyInstaller

---

Project Structure

ParkVision-AI/
│
├── app/                  # Desktop application interface
├── backend/              # AI detection and application logic
├── database/             # Database and Firebase integration
├── models/               # AI model files
├── data/                 # Application data
├── assets/               # Application assets
├── app_paths.py          # Application resource paths
├── requirements.txt      # Python dependencies
├── ParkVision-AI.spec    # PyInstaller configuration
└── README.md             # Project documentation

---

Installation and Setup

Requirements

- Windows 10 or Windows 11
- Python 3.11
- Git
- Internet connection for installing dependencies

1. Clone the Repository

git clone https://github.com/MADEEHA991/ParkVision-AI.git
cd ParkVision-AI

2. Create a Virtual Environment

python -m venv venv

3. Activate the Environment

.\venv\Scripts\Activate.ps1

4. Install Dependencies

Install the compatible PyTorch CPU packages using the official PyTorch installation instructions.

Then install the project dependencies:

pip install -r requirements.txt

5. Run the Application

python -m app.main

---

AI Models

The project uses YOLO models for object detection.

Model files include:

- "models/parking_lot.pt"
- "models/yolo11n.pt"
- "models/road_damage/road_damage.pt"

Ensure that the required model files are available at their specified paths before running the application.

---

Cloud Configuration

The project supports Firebase and Cloudinary integrations.

To configure these services:

- Add your own Firebase service account credentials.
- Configure Cloudinary using environment variables.
- Keep private credentials outside the public repository.
- Never upload API secrets, service account files, or ".env" files to GitHub.

Some cloud features require additional configuration.

---

Screenshots and Demonstration

Smart Parking

"Smart Parking" (screenshots/smart-parking.png)

Traffic Monitoring

"Traffic Monitoring" (screenshots/traffic-monitoring.png)

Road Damage Detection

"Road Damage" (screenshots/road-damage.png)

Road Repair Tracking

"Road Repair" (screenshots/road-repair.png)

Predictive Analytics

"Predictive Analytics" (screenshots/predictive-analytics.png)

Interactive Map

"Interactive Map" (screenshots/interactive-map.png)

AI Assistant

"AI Assistant" (screenshots/ai-assistant.png)

---

Windows Application Download

A packaged Windows desktop version is available through GitHub Releases.

Download: "ParkVision-AI Windows Edition v1.0.0" (https://github.com/MADEEHA991/ParkVision-AI/releases)

The release includes a packaged Windows application that can run without manually installing the project's Python dependencies.

Download the ZIP file, extract it, and launch "ParkVision-AI.exe".

---

Project Status

The ParkVision-AI Windows desktop application has been developed, and its main modules have been tested.

The application includes:

- Smart Parking Availability
- Traffic Monitoring
- Road Damage Detection
- Road Repair Tracking
- Predictive Analytics
- Interactive Map
- AI Assistant

Current limitations:

- Vehicle detection accuracy may vary depending on video quality, visibility, and environmental conditions.
- Interactive map markers currently use illustrative coordinates rather than actual GPS coordinates.

Further improvements and performance optimization are possible.

---

Future Scope

- Development of an Android application.
- Improvements to vehicle detection and counting accuracy.
- Integration of actual GPS-based location information.
- Additional testing and performance optimization.

---

Developer

Madeeha Kousar

- GitHub: "MADEEHA991" (https://github.com/MADEEHA991)
- LinkedIn: "Madeeha Kousar" (https://www.linkedin.com/in/madeeha-kousar-775417346/)

---

ParkVision-AI

Smarter Parking, Safer Roads, Better Cities.