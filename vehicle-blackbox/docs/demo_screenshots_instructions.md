Demo: Take screenshots that prove interconnectivity

This guide shows which windows/tabs to open and which screenshots to capture so you can demonstrate that all components run together.

1) Start demo (recommended)

- Run the provided demo script (double-click `run_demo.bat` or run `.
un_demo.ps1` from PowerShell).

Windows commands (PowerShell):
```powershell
cd vehicle-blackbox
.\run_demo.ps1
```

-or run the batch:
```powershell
cd vehicle-blackbox
.\run_demo.bat
```

2) What the script opens
- PowerShell window A: backend server running `python app.py` (should print "[SERVER] Database ready. Listening on http://127.0.0.1:5050")
- PowerShell window B: optional simulator running `vehicle_simulator.py` (prints simulator status and each POST)
- Browser tab 1: `frontend/index.html` — main dashboard (Start/Stop controls, telemetry gauges)
- Browser tab 2: `frontend/tcp-congestion.html` — TCP Congestion Control dashboard (CWND chart, metrics)
- Browser tab 3: `frontend/wireshark-analysis.html` — Packet Analysis list & details

3) Screenshots to capture (file names suggested)
- `ss_backend.png` — Backend terminal showing server ready message and incoming POST logs
- `ss_simulator.png` — Simulator terminal showing POST attempts (optional if not run)
- `ss_dashboard.png` — Dashboard `index.html` showing live gauges and a recent reading
- `ss_tcp.png` — `tcp-congestion.html` showing CWND value and chart (capture during growth)
- `ss_packets.png` — `wireshark-analysis.html` showing a captured POST packet in the list
- `ss_packet_details.png` — Click the packet and capture the packet details pane showing HTTP payload

4) How to capture (Windows)
- Press `Win+Shift+S` to use Snip & Sketch and select the area to save. Then paste into Paint or save directly.
- Or open Snipping Tool and use "New" → save file.

5) Demo narrative (what to say while showing screenshots)
- "I start the backend and simulator — you can see the server ready log here (show `ss_backend.png`)."
- "When the simulator/dashboard posts telemetry, that HTTP request is captured and appears in the Packet Analysis list (show `ss_packets.png`)."
- "Clicking the packet shows the full HTTP payload which matches the telemetry on the dashboard (show `ss_packet_details.png`)."
- "Simultaneously the TCP Congestion dashboard shows CWND changes when ACKs/losses are simulated (show `ss_tcp.png`)."
- "Finally, the reading is stored in the SQLite database — you can query it to prove persistence."

6) Optional: Quick DB check
```powershell
python - <<'PY'
import sqlite3
c=sqlite3.connect('vehicle-blackbox/data/vehicle_data.db')
for r in c.execute('SELECT id,timestamp,speed,is_anomaly FROM vehicle_data ORDER BY id DESC LIMIT 5'):
    print(r)
c.close()
PY
```

7) Deliverables
- Attach the screenshots to your report or presentation slides and use the demo narrative above.

If you want, I can add a small "Last Event" widget to the main dashboard linking directly to the captured packet in the Packet Analysis page; say "yes" and I'll implement it.