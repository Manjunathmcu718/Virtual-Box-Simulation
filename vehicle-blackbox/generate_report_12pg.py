#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate a 12-page A4 report DOCX for Vehicle-Blackbox and save as DOCX.
Designed to match Times New Roman, 12pt body, 14pt subheads, 16pt titles, 1.5 spacing, 2cm margins.
"""
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def set_margins(doc):
    for section in doc.sections:
        section.top_margin = Inches(0.787)  # 2cm
        section.bottom_margin = Inches(0.787)
        section.left_margin = Inches(0.787)
        section.right_margin = Inches(0.787)


def set_styles(doc):
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.5


def add_page(doc, title, subtitle, paragraphs):
    # Title
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(title)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(16)
    run.font.bold = True

    if subtitle:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(subtitle)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)

    doc.add_paragraph()
    # Body paragraphs
    for para in paragraphs:
        p = doc.add_paragraph(para)
        p.paragraph_format.line_spacing = 1.5
        for run in p.runs:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
    doc.add_page_break()


def build_report(path_docx):
    doc = Document()
    set_margins(doc)
    set_styles(doc)

    # 1 Title Page
    title = 'VEHICLE-BLACKBOX'
    subtitle = 'TCP Congestion Control & Wireshark Packet Analysis Integration'
    paras = [
        'B-Tech CSE (Even Sem 2026)\\nCN & IoT Lab Project',
        'Supervisor: Dr. Amarjeet Kaur',
        'Date: May 2026'
    ]
    add_page(doc, title, subtitle, paras)

    # 2 Abstract
    title = 'ABSTRACT'
    subtitle = ''
    abstract = (
        'Vehicle-Blackbox integrates IoT telemetry generation with TCP congestion monitoring and packet analysis. '
        'The system demonstrates RFC 5681 TCP congestion control states, captures HTTP/TCP/IP packets in a Wireshark-style analyzer, '
        'and provides a multi-tab frontend for real-time visualization. This report documents system architecture, implementation details, '
        'live results, and educational uses.'
    )
    add_page(doc, title, subtitle, [abstract])

    # 3 Table of Contents
    title = 'TABLE OF CONTENTS'
    toc = (
        '1. Introduction\\n2. TCP Congestion Control (C373.2)\\n3. Packet Analysis & Wireshark (C373.4)\\n4. System Architecture\\n'
        '5. Implementation Details\\n6. Frontend & Visualization\\n7. Results & Demonstration\\n8. Conclusion\\nReferences\\nAppendix'
    )
    add_page(doc, title, '', [toc])

    # 4 Introduction
    title = '1. INTRODUCTION'
    intro = (
        'Modern vehicles produce continuous telemetry requiring real-time collection and analysis. The project aims to bridge theory and practice by '
        'showing TCP congestion behavior, packet-level inspection, and IoT telemetry in a single demonstrable system. Students can observe how congestion control '
        'affects throughput, and how captured packets reflect application-layer exchanges.'
    )
    add_page(doc, title, '', [intro])

    # 5 TCP Congestion Control
    title = '2. TCP CONGESTION CONTROL (C373.2)'
    tcp = (
        'This section explains RFC 5681 and the four-state machine: Slow Start, Congestion Avoidance, Fast Recovery, and Timeout. Implementation details include '
        'CWND, SSTHRESH, RTT, and RTO handling in the backend module, with endpoints exposing current metrics and history for charting.'
    )
    add_page(doc, title, '', [tcp])

    # 6 Packet Analysis
    title = '3. PACKET ANALYSIS & WIRESHARK (C373.4)'
    pkt = (
        'The packet analyzer captures HTTP request/response pairs and records IP/TCP/HTTP headers, payload, and sizes. It supports Wireshark-style filters (ip.src, ip.dst, tcp.port, http.method) '
        'and provides packet details in hex and ASCII for inspection.'
    )
    add_page(doc, title, '', [pkt])

    # 7 System Architecture
    title = '4. SYSTEM ARCHITECTURE'
    arch = (
        'High-level components: Flask backend (port 5050), SQLite DB, TCP monitor, packet analyzer, simulator (Python and browser), and multi-tab frontend. Data flows from simulator -> backend -> monitors -> frontend.'
    )
    add_page(doc, title, '', [arch])

    # 8 Implementation Details
    title = '5. IMPLEMENTATION DETAILS'
    impl = (
        'Key files: backend/app.py, backend/tcp_congestion_monitor.py, backend/packet_analyzer.py, simulator/vehicle_simulator.py, frontend/*.html/js. '
        'API endpoints follow RESTful JSON patterns; database schema includes vehicle_data, anomalies, and packets tables.'
    )
    add_page(doc, title, '', [impl])

    # 9 Frontend & Visualization
    title = '6. FRONTEND & VISUALIZATION'
    front = (
        'Dashboard uses Chart.js for gauges and time-series charts; TCP tab shows CWND history and state; Packet tab lists captured packets with details and filters. '
        'All tabs poll API every second for live updates.'
    )
    add_page(doc, title, '', [front])

    # 10 Results & Demonstration
    title = '7. RESULTS & DEMONSTRATION'
    res = (
        'Deployment: backend on http://127.0.0.1:5050, simulator posts telemetry, run_demo scripts launch three browser tabs. API responses include /api/stats, /api/tcp/congestion, /api/packets/stats. Live observations show CWND growth and packet captures.'
    )
    add_page(doc, title, '', [res])

    # 11 Conclusion
    title = '8. CONCLUSION'
    conc = (
        'Vehicle-Blackbox demonstrates the interplay of IoT telemetry, TCP congestion control, and packet analysis. The modular design allows further enhancements like real pcap export, QUIC support, and multiple connections.'
    )
    add_page(doc, title, '', [conc])

    # 12 Appendix
    title = 'APPENDIX: API DOCUMENTATION'
    appdx = (
        'Appendix includes API endpoints, sample JSON payloads, and brief usage instructions for POST/GET endpoints used by frontend and simulator. Use /api/data to post telemetry and /api/tcp/congestion to retrieve current TCP metrics.'
    )
    add_page(doc, title, '', [appdx])

    doc.save(path_docx)

if __name__ == '__main__':
    out = 'd:/CN_LAB/vehicle-blackbox/VEHICLE-BLACKBOX-Report-12pg.docx'
    build_report(out)
    print('Created', out)
