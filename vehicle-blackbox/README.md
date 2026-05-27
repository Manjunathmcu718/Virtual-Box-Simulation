# Vehicle Black Box Simulation System

A vehicle black box simulation project with real-time telemetry, anomaly detection, TCP congestion monitoring, and Wireshark-style packet analysis.

The system includes a Flask REST API, SQLite storage, a Python vehicle simulator, and a browser dashboard for visualizing sensor readings and networking behavior.

## Features

- Real-time vehicle telemetry dashboard
- Speed, temperature, and acceleration monitoring
- Crash, overheating, and sudden-stop anomaly detection
- CSV export of stored vehicle data
- TCP congestion control visualization
- Wireshark-style HTTP packet capture and inspection
- Packet filtering and packet statistics
- Optional Python simulator for continuous sensor data
- Optional MQTT publishing from the simulator

## Project Structure

```text
vehicle-blackbox/
+-- backend/
|   +-- app.py                      # Flask REST API server
|   +-- anomaly_detector.py         # Vehicle anomaly detection rules
|   +-- database.py                 # SQLite database setup/helpers
|   +-- packet_analyzer.py          # Wireshark-style packet analyzer
|   +-- tcp_congestion_monitor.py   # TCP congestion control simulator
|   +-- requirements.txt            # Python dependencies
+-- data/
|   +-- blackbox.db                 # SQLite database
+-- docs/
|   +-- demo_screenshots_instructions.md
+-- frontend/
|   +-- index.html                  # Main dashboard
|   +-- tcp-congestion.html         # TCP congestion page
|   +-- wireshark-analysis.html     # Packet analysis page
|   +-- networking.html             # Networking concepts page
|   +-- about.html
|   +-- setup.html
|   +-- css/
|   +-- js/
+-- simulator/
|   +-- vehicle_simulator.py        # Sensor data generator
+-- run_demo.bat                    # Windows demo launcher
+-- run_demo.ps1                    # PowerShell demo launcher
```

## Tech Stack

- Backend: Python, Flask, Flask-CORS
- Database: SQLite
- Frontend: HTML, CSS, JavaScript, Chart.js
- Simulator: Python requests, optional MQTT
- Networking concepts: HTTP, TCP/IP, packet inspection, congestion control

## Requirements

- Python 3.10 or newer
- A modern web browser
- Windows PowerShell or terminal

## Installation

Clone the repository:

```bash
git clone https://github.com/your-username/vehicle-blackbox.git
cd vehicle-blackbox
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```powershell
.\.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Install backend dependencies:

```bash
cd backend
pip install -r requirements.txt
```

## Running the Project

### 1. Start the Backend API

From the `backend` folder:

```bash
python app.py
```

The API runs at:

```text
http://127.0.0.1:5050
```

### 2. Open the Dashboard

Open this file in your browser:

```text
frontend/index.html
```

Then click the start button in the dashboard to begin frontend-generated telemetry.

### 3. Optional: Start the Python Simulator

In a second terminal:

```bash
cd simulator
python vehicle_simulator.py
```

The simulator sends one vehicle reading per second to the Flask API.

## Quick Demo on Windows

You can run the demo launcher from the project root:

```powershell
.\run_demo.ps1
```

Or:

```bat
run_demo.bat
```

The launcher starts the backend, starts the simulator, and opens the main dashboard pages.

## API Endpoints

### Vehicle Data

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/data` | Store a vehicle reading and check for anomalies |
| GET | `/api/data` | Fetch recent vehicle readings |
| GET | `/api/alerts` | Fetch recent anomaly records |
| GET | `/api/export` | Export all vehicle data as CSV |
| GET | `/api/stats` | Fetch summary statistics |

Example vehicle reading:

```json
{
  "speed": 65.4,
  "temperature": 48.2,
  "acceleration": 0.8
}
```

### TCP Congestion Monitoring

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/tcp/congestion` | Get current congestion metrics |
| GET | `/api/tcp/congestion/history` | Get congestion history for charts |
| GET | `/api/tcp/congestion/state` | Get current TCP state explanation |
| POST | `/api/tcp/congestion/reset` | Reset TCP congestion monitor |

### Packet Analysis

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/packets/capture` | Manually capture a sample packet |
| GET | `/api/packets/list` | List captured packets |
| GET | `/api/packets/stats` | View packet statistics |
| GET | `/api/packets/filter` | Filter packets by field/value |
| GET | `/api/packets/export` | Export packet capture as text |
| POST | `/api/packets/clear` | Clear packet capture buffer |

## Anomaly Detection Rules

| Condition | Rule |
| --- | --- |
| Crash | `acceleration < -7 m/s^2` |
| Overheating | `temperature > 90 C` |
| Sudden stop | `acceleration < -5 m/s^2` and `speed < 10 km/h` |

## Optional Environment Variables

| Variable | Used By | Description |
| --- | --- | --- |
| `API_KEY` | Backend and simulator | Enables simple `X-API-Key` authentication |
| `SERVER_URL` | Simulator | Overrides the API endpoint |
| `PACKET_LOSS_PERCENT` | Simulator | Simulates packet loss |
| `EXTRA_LATENCY_MS` | Simulator | Adds send delay in milliseconds |
| `MQTT_BROKER` | Simulator | Enables MQTT publishing |
| `MQTT_PORT` | Simulator | MQTT broker port, default `1883` |
| `MQTT_CLIENT_ID` | Simulator | MQTT client identifier |
| `FLASK_DEBUG` | Backend | Enables Flask debug mode when set to `1`, `true`, `yes`, or `on` |

Example:

```powershell
$env:PACKET_LOSS_PERCENT = "10"
$env:EXTRA_LATENCY_MS = "250"
python simulator\vehicle_simulator.py
```

## Frontend Pages

| Page | Purpose |
| --- | --- |
| `frontend/index.html` | Main vehicle telemetry dashboard |
| `frontend/tcp-congestion.html` | TCP congestion control visualization |
| `frontend/wireshark-analysis.html` | Packet capture and inspection |
| `frontend/networking.html` | Networking concepts and protocol visualization |
| `frontend/setup.html` | Setup guide |
| `frontend/about.html` | Project overview |

## Notes for GitHub

- The SQLite database file in `data/blackbox.db` is generated runtime data. You may remove it before pushing if you want a clean repository history.
- Add a `.gitignore` if your repository does not already have one, especially for `.venv/`, `__pycache__/`, and generated database files.
- Replace `your-username` in the clone URL with your actual GitHub username.

## License

This project is intended for academic and learning purposes. Add your preferred license before publishing publicly.
