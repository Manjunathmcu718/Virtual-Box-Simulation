# Vehicle Black Box Simulation System

This project simulates a vehicle black box with **advanced networking features**. It includes a Flask REST API, SQLite storage, a Python simulator, and a comprehensive browser dashboard with real-time telemetry, network analysis, and packet inspection.

**🎓 Course Modules Covered:**
- **C373.1** - Introduction to Computer Networks (TCP/IP protocols)
- **C373.2** - Socket Programming & Network Simulator (TCP Congestion Control, Slow Start, Fast Recovery)
- **C373.3** - IoT Development (sensor data streams, MQTT support)
- **C373.4** - Wireshark Packet Analysis (TCP/IP headers, HTTP packet capture, filtering)

## Folder Structure

```text
vehicle-blackbox/
├── backend/
│   ├── app.py                      Flask REST API server
│   ├── tcp_congestion_monitor.py   C373.2 - TCP Congestion Control tracking
│   ├── packet_analyzer.py          C373.4 - Wireshark-style packet analysis
│   ├── anomaly_detector.py         Anomaly detection logic
│   ├── database.py                 SQLite helpers
│   └── requirements.txt
├── simulator/                       Optional Python vehicle data generator
├── frontend/
│   ├── index.html                  Main dashboard
│   ├── tcp-congestion.html         📊 C373.2 - TCP Congestion Analysis
│   ├── wireshark-analysis.html     🔍 C373.4 - Packet Analysis & Inspection
│   ├── networking.html             Network protocols & visualization
│   ├── about.html, setup.html       Documentation
│   ├── js/                          JavaScript logic
│   └── css/                         Styling
└── data/                            SQLite database (auto-created)
```

## Setup

### 1. Install Python dependencies

```powershell
cd vehicle-blackbox\backend
pip install -r requirements.txt
```

### 2. Start the Flask server

```powershell
python app.py
```

The API runs at `http://127.0.0.1:5050`.

### 3. Open the browser dashboard

Open `vehicle-blackbox/frontend/index.html` in a browser and click `Start`.

### 4. Optional: Start the Python simulator

```powershell
cd vehicle-blackbox\simulator
python vehicle_simulator.py
```

## API Endpoints

### Vehicle Data & Anomaly Detection
```text
POST /api/data        Receive vehicle reading (auto-captures packets)
GET  /api/data        Fetch last N readings
GET  /api/alerts      Fetch anomaly records only
GET  /api/export      Download all data as CSV
GET  /api/stats       Summary statistics
```

### C373.2 - TCP Congestion Control Monitoring
```text
GET  /api/tcp/congestion          Get current TCP metrics (CWND, SSTHRESH, packet loss)
GET  /api/tcp/congestion/history  Get TCP metrics history for charting
GET  /api/tcp/congestion/state    Explain current TCP state & formulas
POST /api/tcp/congestion/reset    Reset TCP monitor
```

### C373.4 - Wireshark Packet Analysis
```text
POST /api/packets/capture        Capture a packet manually
GET  /api/packets/list           Get captured packets (Wireshark list)
GET  /api/packets/stats          Get packet statistics
GET  /api/packets/filter         Filter packets (ip.src, tcp.port, http.method)
GET  /api/packets/export         Export packets as pcap text
POST /api/packets/clear          Clear packet capture buffer
```

## Features

### 🎯 Main Dashboard (`index.html`)
- Real-time vehicle telemetry gauges (speed, temperature, acceleration)
- Live alert detection for anomalies
- Network simulation controls (packet loss, latency)
- Data export to CSV

### 📊 TCP Congestion Control (`tcp-congestion.html`) - C373.2
- **Monitors TCP State:** Slow Start, Congestion Avoidance, Fast Recovery
- **Tracks Metrics:**
  - CWND (Congestion Window)
  - SSTHRESH (Slow Start Threshold)
  - RTT (Round Trip Time)
  - RTO (Retransmission Timeout)
  - Packet loss & congestion events
- **Educational Visualizations:**
  - CWND growth curves over time
  - Packet loss tracking
  - TCP state transitions
- **Formulas Displayed:**
  - Slow Start: CWND doubles each RTT
  - Congestion Avoidance: CWND += 1 MSS per RTT
  - Fast Recovery: CWND = SSTHRESH + 3

### 🔍 Wireshark Packet Analysis (`wireshark-analysis.html`) - C373.4
- **Packet Capture:** Automatically captures all HTTP requests/responses
- **Packet List:** View full packet details like Wireshark
- **TCP/IP Headers:** Inspect source/destination IPs, ports, flags, sequence numbers
- **HTTP Layer:** View HTTP methods, URIs, status codes
- **Payload Inspection:** View raw packet data
- **Filtering:** Use Wireshark-style filters:
  - `ip.src` - filter by source IP
  - `ip.dst` - filter by destination IP
  - `tcp.port` - filter by TCP port
  - `http.method` - filter by HTTP method (GET, POST)
- **Statistics:** Total packets, bytes, protocol distribution
- **Export:** Download packets in pcap text format

## Anomaly Thresholds

```text
Crash        acceleration < -7 m/s^2
Overheating  temperature  > 90 C
Sudden stop  acceleration < -5 AND speed < 10 km/h
```

## Quick Run

Open three VS Code terminals:

```powershell
# Terminal 1: Start backend server
cd vehicle-blackbox\backend
python app.py

# Terminal 2 (optional): Start vehicle simulator
cd vehicle-blackbox\simulator
python vehicle_simulator.py

# Terminal 3: Open dashboard in browser
Open vehicle-blackbox\frontend\index.html
```

## Frontend Pages

| Page | Purpose | Course Module |
|------|---------|---------------|
| `index.html` | Vehicle dashboard & telemetry | C373.3 (IoT) |
| `tcp-congestion.html` | TCP congestion control visualization | **C373.2** |
| `wireshark-analysis.html` | Packet capture & analysis | **C373.4** |
| `networking.html` | Network concepts & protocols | C373.1 |
| `about.html` | Project overview | - |
| `setup.html` | Setup instructions | - |

## Network Concepts Demonstrated

| Concept | Location | Details |
|---------|----------|---------|
| **TCP/IP Protocol Stack** | All endpoints | HTTP over TCP/IP sockets |
| **Client-Server Model** | Flask server + browser/simulator clients | Socket-based communication |
| **TCP Congestion Control** | `tcp_congestion_monitor.py` | RFC 5681 - Slow Start, CA, Fast Recovery |
| **Packet Analysis** | `packet_analyzer.py` | Wireshark-style TCP/IP header inspection |
| **HTTP Protocol** | REST API endpoints | Request/response with JSON payloads |
| **MQTT Protocol** | `vehicle_simulator.py` (optional) | Alternative IoT messaging |
| **Data Streaming** | Continuous telemetry | Real-time sensor data via HTTP POST |

## Running a Demo

1. **Start server:** `python app.py` in `backend/`
2. **Open dashboard:** `index.html` in browser
3. **Click "Start"** to begin telemetry simulation
4. **View TCP Analysis:** Click "📊 TCP Analysis" in sidebar to see congestion control behavior
5. **View Packet Analysis:** Click "🔍 Packet Analysis" to see HTTP packets being captured
6. **Trigger anomalies:** Use network simulation controls or check "Simulate Network Issues"
7. **Export data:** Click "⬇ CSV" or "Export PCAP" to download reports

## Technologies Used

- **Backend:** Python, Flask, SQLite
- **Frontend:** HTML5, CSS3, JavaScript, Chart.js
- **Protocols:** HTTP, TCP/IP, MQTT (optional)
- **Networking:** Socket programming, packet analysis, congestion control

