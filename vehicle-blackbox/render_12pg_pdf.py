#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Render a 12-page PDF for the Vehicle-Blackbox report using ReportLab.
"""
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT = 'D:/CN_LAB/vehicle-blackbox/VEHICLE-BLACKBOX-Report-12pg.pdf'

# Try to register Times New Roman from Windows fonts; fallback to built-in Times-Roman
font_name = 'Times-Roman'
font_paths = [
    os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', 'times.ttf'),
    os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', 'Times New Roman.ttf'),
    os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', 'timesi.ttf'),
]
for p in font_paths:
    if os.path.exists(p):
        try:
            pdfmetrics.registerFont(TTFont('TimesNewRoman', p))
            font_name = 'TimesNewRoman'
            break
        except Exception:
            pass

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 2 * cm
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN
START_Y = PAGE_HEIGHT - MARGIN

# Define the 12 pages content (titles/subtitles/body)
pages = []

pages.append({
    'title': 'VEHICLE-BLACKBOX',
    'subtitle': 'TCP Congestion Control & Wireshark Packet Analysis Integration',
    'body': [
        'B-Tech CSE (Even Sem 2026)\nCN & IoT Lab Project',
        'Supervisor: Dr. Amarjeet Kaur',
        'Date: May 2026'
    ]
})

pages.append({
    'title': 'ABSTRACT',
    'subtitle': '',
    'body': [
        'Vehicle-Blackbox integrates IoT telemetry generation with TCP congestion monitoring and packet analysis. The system demonstrates RFC 5681 TCP congestion control states, captures HTTP/TCP/IP packets in a Wireshark-style analyzer, and provides a multi-tab frontend for real-time visualization. This report documents system architecture, implementation details, live results, and educational uses.'
    ]
})

pages.append({
    'title': 'TABLE OF CONTENTS',
    'subtitle': '',
    'body': ['1. Introduction  2. TCP Congestion Control (C373.2)  3. Packet Analysis & Wireshark (C373.4)  4. System Architecture',
             '5. Implementation Details  6. Frontend & Visualization  7. Results & Demonstration  8. Conclusion  References  Appendix']
})

pages.append({
    'title': '1. INTRODUCTION',
    'subtitle': '',
    'body': ['Modern vehicles produce continuous telemetry requiring real-time collection and analysis. The project aims to bridge theory and practice by showing TCP congestion behavior, packet-level inspection, and IoT telemetry in a single demonstrable system. Students can observe how congestion control affects throughput, and how captured packets reflect application-layer exchanges.']
})

pages.append({
    'title': '2. TCP CONGESTION CONTROL (C373.2)',
    'subtitle': '',
    'body': ['This section explains RFC 5681 and the four-state machine: Slow Start, Congestion Avoidance, Fast Recovery, and Timeout. Implementation details include CWND, SSTHRESH, RTT, and RTO handling in the backend module, with endpoints exposing current metrics and history for charting.']
})

pages.append({
    'title': '3. PACKET ANALYSIS & WIRESHARK (C373.4)',
    'subtitle': '',
    'body': ['The packet analyzer captures HTTP request/response pairs and records IP/TCP/HTTP headers, payload, and sizes. It supports Wireshark-style filters (ip.src, ip.dst, tcp.port, http.method) and provides packet details in hex and ASCII for inspection.']
})

pages.append({
    'title': '4. SYSTEM ARCHITECTURE',
    'subtitle': '',
    'body': ['High-level components: Flask backend (port 5050), SQLite DB, TCP monitor, packet analyzer, simulator (Python and browser), and multi-tab frontend. Data flows from simulator -> backend -> monitors -> frontend.']
})

pages.append({
    'title': '5. IMPLEMENTATION DETAILS',
    'subtitle': '',
    'body': ['Key files: backend/app.py, backend/tcp_congestion_monitor.py, backend/packet_analyzer.py, simulator/vehicle_simulator.py, frontend/*.html/js. API endpoints follow RESTful JSON patterns; database schema includes vehicle_data, anomalies, and packets tables.']
})

pages.append({
    'title': '6. FRONTEND & VISUALIZATION',
    'subtitle': '',
    'body': ['Dashboard uses Chart.js for gauges and time-series charts; TCP tab shows CWND history and state; Packet tab lists captured packets with details and filters. All tabs poll API every second for live updates.']
})

pages.append({
    'title': '7. RESULTS & DEMONSTRATION',
    'subtitle': '',
    'body': ['Deployment: backend on http://127.0.0.1:5050, simulator posts telemetry, run_demo scripts launch three browser tabs. API responses include /api/stats, /api/tcp/congestion, /api/packets/stats. Live observations show CWND growth and packet captures.']
})

pages.append({
    'title': '8. CONCLUSION',
    'subtitle': '',
    'body': ['Vehicle-Blackbox demonstrates the interplay of IoT telemetry, TCP congestion control, and packet analysis. The modular design allows further enhancements like real pcap export, QUIC support, and multiple connections.']
})

pages.append({
    'title': 'APPENDIX: API DOCUMENTATION',
    'subtitle': '',
    'body': ['Appendix includes API endpoints, sample JSON payloads, and brief usage instructions for POST/GET endpoints used by frontend and simulator. Use /api/data to post telemetry and /api/tcp/congestion to retrieve current TCP metrics.']
})

# Ensure exactly 12 pages
if len(pages) != 12:
    raise SystemExit('Expected 12 pages, got %d' % len(pages))

c = canvas.Canvas(OUT, pagesize=A4)

for page in pages:
    # Title
    if page['title']:
        c.setFont(font_name, 16)
        c.drawCentredString(PAGE_WIDTH / 2.0, START_Y - 1*cm, page['title'])
    # Subtitle
    if page['subtitle']:
        c.setFont(font_name, 14)
        c.drawCentredString(PAGE_WIDTH / 2.0, START_Y - 2*cm, page['subtitle'])

    # Body text
    y = START_Y - 3.5*cm
    c.setFont(font_name, 12)
    leading = 12 * 1.5
    for para in page['body']:
        lines = []
        # simple wrap
        words = para.split()
        line = ''
        for w in words:
            test = (line + ' ' + w).strip()
            width = c.stringWidth(test, font_name, 12)
            if width <= (CONTENT_WIDTH):
                line = test
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)
        for ln in lines:
            c.drawString(MARGIN, y, ln)
            y -= leading
            if y < MARGIN + 2*cm:
                # stop early; remaining text will be truncated to keep page count exact
                break
        y -= leading/2
        if y < MARGIN + 2*cm:
            break

    # Page number bottom center (Arabic for main pages)
    # For simplicity, make prelim pages (first 3) Roman numerals, rest Arabic
    pindex = pages.index(page)
    if pindex < 3:
        # Roman numerals i, ii, iii
        roman = ['i', 'ii', 'iii']
        page_num = roman[pindex]
    else:
        page_num = str(pindex - 2)
    c.setFont(font_name, 10)
    c.drawCentredString(PAGE_WIDTH / 2.0, MARGIN/2.0, page_num)

    c.showPage()

c.save()
print('Saved PDF to', OUT)
