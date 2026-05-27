# app.py - Flask REST API server
# Receives vehicle data, stores it, serves dashboard queries
# Extended with C373.2 (TCP Congestion Control) and C373.4 (Wireshark Packet Analysis)

import csv
import io
from datetime import datetime, timezone

import os
import json
from flask import Flask, Response, jsonify, request
from flask_cors import CORS

from anomaly_detector import detect_anomaly
from database import get_connection, init_db
from tcp_congestion_monitor import tcp_monitor
from packet_analyzer import packet_analyzer

app = Flask(__name__)
CORS(app)

init_db()
print("[SERVER] Database ready. Listening on http://127.0.0.1:5050")

# Optional API key for simple device authentication. If set, clients must send
# header 'X-API-Key' with the matching value.
API_KEY = os.environ.get('API_KEY')
if API_KEY:
    print('[SERVER] API key authentication enabled')


@app.route('/api/data', methods=['POST'])
def receive_data():
    # Simple API key check (optional)
    if API_KEY:
        key = request.headers.get('X-API-Key')
        if key != API_KEY:
            return jsonify({"error": "invalid or missing API key"}), 401

    payload = request.get_json() or {}

    try:
        speed = float(payload['speed'])
        temperature = float(payload['temperature'])
        acceleration = float(payload['acceleration'])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "speed, temperature, and acceleration are required numbers"}), 400

    timestamp = payload.get('timestamp', datetime.now(timezone.utc).isoformat())

    is_anomaly, anomaly_type, anomaly_msg = detect_anomaly(
        speed, temperature, acceleration
    )

    flag = "ANOMALY" if is_anomaly else "normal"
    print(
        f"[{timestamp}] {flag:7} | "
        f"spd={speed:6.1f} km/h | "
        f"tmp={temperature:5.1f} C | "
        f"acc={acceleration:+6.2f} m/s^2"
        + (f" | {anomaly_msg}" if is_anomaly else "")
    )

    conn = get_connection()
    conn.execute('''
        INSERT INTO vehicle_data
            (timestamp, speed, temperature, acceleration,
             is_anomaly, anomaly_type, anomaly_msg)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (timestamp, speed, temperature, acceleration,
          int(is_anomaly), anomaly_type, anomaly_msg))
    conn.commit()
    conn.close()

    # C373.4 - Capture this HTTP request for packet analysis (Wireshark-style)
    headers = {'Content-Type': 'application/json'}
    packet_analyzer.capture_http_request(
        method='POST',
        path='/api/data',
        headers=headers,
        body=json.dumps(payload),
        client_ip=request.remote_addr,
        server_ip='127.0.0.1'
    )

    response_data = {
        "status": "received",
        "is_anomaly": is_anomaly,
        "anomaly_type": anomaly_type,
        "message": anomaly_msg
    }

    # Capture the response packet
    packet_analyzer.capture_http_response(
        status_code=201,
        response_body=json.dumps(response_data),
        server_ip='127.0.0.1',
        client_ip=request.remote_addr
    )

    return jsonify(response_data), 201


@app.route('/api/data', methods=['GET'])
def get_data():
    limit = request.args.get('limit', 60, type=int)
    limit = min(max(limit, 1), 500)

    conn = get_connection()
    rows = conn.execute(
        'SELECT * FROM vehicle_data ORDER BY id DESC LIMIT ?', (limit,)
    ).fetchall()
    conn.close()

    records = [dict(r) for r in reversed(rows)]
    return jsonify(records)


@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM vehicle_data WHERE is_anomaly = 1 ORDER BY id DESC LIMIT 20"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/export', methods=['GET'])
def export_csv():
    conn = get_connection()
    rows = conn.execute('SELECT * FROM vehicle_data ORDER BY id ASC').fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "id", "timestamp", "speed", "temperature", "acceleration",
        "is_anomaly", "anomaly_type", "anomaly_msg"
    ])
    for row in rows:
        writer.writerow([
            row["id"], row["timestamp"], row["speed"], row["temperature"],
            row["acceleration"], row["is_anomaly"], row["anomaly_type"],
            row["anomaly_msg"]
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=blackbox_export.csv"}
    )


@app.route('/api/stats', methods=['GET'])
def get_stats():
    conn = get_connection()
    row = conn.execute('''
        SELECT
            COUNT(*)                   AS total,
            ROUND(AVG(speed), 1)       AS avg_speed,
            ROUND(MAX(speed), 1)       AS max_speed,
            ROUND(AVG(temperature), 1) AS avg_temp,
            ROUND(MAX(temperature), 1) AS max_temp,
            COALESCE(SUM(is_anomaly), 0) AS total_anomalies
        FROM vehicle_data
    ''').fetchone()
    conn.close()
    return jsonify(dict(row))


# ============================================================================
# C373.2 - TCP CONGESTION CONTROL MONITORING ENDPOINTS
# ============================================================================

@app.route('/api/tcp/congestion', methods=['GET'])
def get_tcp_congestion_metrics():
    """Get current TCP congestion control metrics (C373.2)."""
    tcp_monitor.simulate_network_tick()
    metrics = tcp_monitor.get_metrics()
    return jsonify(metrics)


@app.route('/api/tcp/congestion/history', methods=['GET'])
def get_tcp_congestion_history():
    """Get TCP congestion metrics history for charting."""
    history = tcp_monitor.get_history()
    return jsonify({
        "history": history,
        "total_samples": len(history)
    })


@app.route('/api/tcp/congestion/state', methods=['GET'])
def get_tcp_state_explanation():
    """Get explanation of current TCP state and formulas."""
    return jsonify(tcp_monitor.explain_state())


@app.route('/api/tcp/congestion/reset', methods=['POST'])
def reset_tcp_monitor():
    """Reset TCP congestion monitor."""
    global tcp_monitor
    from tcp_congestion_monitor import TCPCongestionMonitor
    tcp_monitor = TCPCongestionMonitor()
    return jsonify({"status": "TCP monitor reset"})


# ============================================================================
# C373.4 - WIRESHARK-STYLE PACKET ANALYSIS ENDPOINTS
# ============================================================================

@app.route('/api/packets/capture', methods=['POST'])
def capture_packet():
    """Manually capture a packet (for testing)."""
    payload = request.get_json() or {}
    
    pkt_type = payload.get('type', 'request')  # request or response
    
    if pkt_type == 'request':
        method = payload.get('method', 'GET')
        path = payload.get('path', '/api/data')
        headers = payload.get('headers', {'Content-Type': 'application/json'})
        body = payload.get('body', '')
        
        pkt = packet_analyzer.capture_http_request(
            method, path, headers, json.dumps(body) if isinstance(body, dict) else body
        )
    else:
        status = payload.get('status', 200)
        body = payload.get('body', '')
        pkt = packet_analyzer.capture_http_response(
            status, json.dumps(body) if isinstance(body, dict) else body
        )
    
    return jsonify(pkt), 201


@app.route('/api/packets/list', methods=['GET'])
def get_packets():
    """Get captured packets (Wireshark packet list)."""
    limit = request.args.get('limit', 50, type=int)
    packets = packet_analyzer.get_packets(limit=min(limit, 500))
    return jsonify(packets)


@app.route('/api/packets/stats', methods=['GET'])
def get_packet_stats():
    """Get packet statistics (Wireshark stats)."""
    stats = packet_analyzer.get_stats()
    return jsonify(stats)


@app.route('/api/packets/filter', methods=['GET'])
def filter_packets():
    """Filter packets like Wireshark (ip.src, tcp.port, http.method, etc.)."""
    filter_type = request.args.get('type', 'ip.src')
    filter_value = request.args.get('value', '')
    
    if not filter_value:
        return jsonify({"error": "filter value required"}), 400
    
    filtered = packet_analyzer.filter_packets(filter_type, filter_value)
    return jsonify({
        "filter": f"{filter_type}={filter_value}",
        "results": filtered,
        "count": len(filtered)
    })


@app.route('/api/packets/export', methods=['GET'])
def export_packets():
    """Export packets in tcpdump/Wireshark text format."""
    export_text = packet_analyzer.export_pcap_text()
    return Response(
        export_text,
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=packets.pcap.txt"}
    )


@app.route('/api/packets/clear', methods=['POST'])
def clear_packets():
    """Clear packet capture buffer."""
    global packet_analyzer
    from packet_analyzer import PacketAnalyzer
    packet_analyzer = PacketAnalyzer()
    return jsonify({"status": "Packet buffer cleared"})


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', '').lower() in {'1', 'true', 'yes', 'on'}
    app.run(host='0.0.0.0', port=5050, debug=debug_mode)
