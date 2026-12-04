ParkVision-AI



AI-Powered Smart City Management System



ParkVision-AI is an AI-powered Windows desktop application designed to support smarter city management using artificial intelligence, computer vision, and data analytics.



It integrates smart parking, traffic monitoring, road damage detection, road repair tracking, predictive analytics, interactive maps, and an AI assistant into one platform.



Features



1\. Smart Parking Availability



\- Detects vehicles in parking areas using YOLO.

\- Monitors occupied and available parking spaces.

\- Displays parking availability information.



2\. Traffic Monitoring



\- Detects and counts vehicles from traffic videos.

\- Identifies cars, buses, trucks, and motorcycles.

\- Estimates traffic density and congestion levels.

\- Stores traffic monitoring history.



3\. Road Damage Detection



\- Detects road damage, including potholes and cracks.

\- Supports road image and video analysis.

\- Saves detection results for further review.



4\. Road Repair Tracking



\- Maintains road repair records.

\- Tracks repair progress and status.

\- Stores repair evidence and related information.



5\. Predictive Analytics



\- Analyzes stored parking, traffic, and road-related information.

\- Provides analytical insights through the dashboard.



6\. Interactive Map



\- Displays geographic information through an interactive map.

\- Helps visualize relevant city information.



7\. AI Assistant



\- Provides an assistant interface for querying stored application information.

\- Helps users explore parking, traffic, and road repair data.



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



Project Structure



ParkVision-AI/

â”‚

â”œâ”€â”€ app/                 # Desktop application interface

â”œâ”€â”€ backend/             # AI detection and application logic

â”œâ”€â”€ database/            # Database and Firebase integration

â”œâ”€â”€ models/              # AI model files

â”œâ”€â”€ data/                # Application data

â”œâ”€â”€ assets/              # Application assets

â”œâ”€â”€ app\_paths.py         # Application resource paths

â”œâ”€â”€ requirements.txt     # Python dependencies

â”œâ”€â”€ ParkVision-AI.spec   # PyInstaller configuration

â””â”€â”€ README.md



Installation and Setup



Requirements



\- Windows 10 or Windows 11

\- Python 3.11

\- Git

\- Internet connection for installing dependencies



1\. Clone the Repository



git clone https://github.com/MADEEHA991/ParkVision-AI.git

cd ParkVision-AI



2\. Create a Virtual Environment



python -m venv venv



3\. Activate the Environment



.\\venv\\Scripts\\Activate.ps1



4\. Install Dependencies



Install the compatible PyTorch CPU packages using the official PyTorch installation instructions.



Then install the project dependencies:



pip install -r requirements.txt



5\. Run the Application



python -m app.main



AI Models



The project uses YOLO models for object detection.



The model files include:



\- "models/parking\_lot.pt"

\- "models/yolo11n.pt"

\- "models/road\_damage/road\_damage.pt"



Ensure that the model files are available at the specified paths before running the application.



Cloud Configuration



The project supports Firebase and Cloudinary integrations.



To configure these services:



\- Add your own Firebase service account credentials.

\- Configure Cloudinary using environment variables.

\- Keep private credentials outside the public repository.

\- Never upload API secrets, service account files, or ".env" files to GitHub.



Some cloud features require additional configuration.



Screenshots and Demonstration



### Smart Parking
![Smart Parking](screenshots/smart-parking.png)

### Traffic Monitoring
![Traffic Monitoring](screenshots/traffic-monitoring.png)

### Road Damage Detection
![Road Damage](screenshots/road-damage.png)

### Road Repair Tracking
![Road Repair](screenshots/road-repair.png)

### Predictive Analytics
![Predictive Analytics](screenshots/predictive-analytics.png)

### Interactive Map
![Interactive Map](screenshots/interactive-map.png)

### AI Assistant
![AI Assistant](screenshots/ai-assistant.png)



Windows Executable



A packaged Windows desktop application will be published through the GitHub Releases section when the release is ready.



The executable will allow users to run the application without manually installing Python dependencies.



Project Status



The Windows desktop application has been developed, and its main modules have been tested.



Vehicle detection and counting may have some inaccuracies depending on video quality, visibility, and environmental conditions. Further improvements are possible.



Future Scope



\- Development of an Android application.

\- Improvements to vehicle detection and counting.

\- Additional testing and performance optimization.



Developer



Madeeha Kousar



\- GitHub: https://github.com/MADEEHA991

\- LinkedIn: https://www.linkedin.com/in/madeeha-kousar-775417346/



\---



ParkVision-AI



Smarter Parking, Safer Roads, Better Cities.
