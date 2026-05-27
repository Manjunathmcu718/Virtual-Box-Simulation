# packet_analyzer.py
# Packet sniffer and analyzer - demonstrates C373.4 Wireshark concepts
# Analyzes HTTP requests/responses, TCP headers, payload inspection
# Builds packet capture logs similar to Wireshark

from datetime import datetime, timezone
from collections import deque
import hashlib
import json

class PacketAnalyzer:
    """
    Analyzes network packets and builds packet capture logs.
    Demonstrates Wireshark packet analysis concepts:
    - TCP/IP header inspection
    - Payload analysis
    - Protocol identification
    - Packet statistics
    """
    
    def __init__(self):
        self.packets = deque(maxlen=500)  # Store last 500 packets
        self.stats = {
            "total_packets": 0,
            "total_bytes": 0,
            "protocols": {},
            "source_ips": {},
            "dest_ips": {},
            "ports": {}
        }
        self.packet_counter = 0
        
    def capture_http_request(self, method, path, headers, body, client_ip="127.0.0.1", server_ip="127.0.0.1"):
        """Capture an HTTP request like Wireshark would."""
        self.packet_counter += 1
        
        # Calculate payload size
        payload_size = len(body) if body else 0
        http_header_size = len(method) + len(path) + sum(len(k) + len(v) for k, v in headers.items()) + 100
        
        packet = {
            "number": self.packet_counter,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "protocol": "HTTP",
            "tcp_layer": {
                "src_ip": client_ip,
                "dest_ip": server_ip,
                "src_port": 54321 + (self.packet_counter % 100),
                "dest_port": 5050,
                "seq_number": (self.packet_counter * 1000) % (2**32),
                "ack_number": ((self.packet_counter - 1) * 1000) % (2**32),
                "flags": "PSH,ACK" if method == "POST" else "ACK"
            },
            "http_layer": {
                "method": method,
                "uri": path,
                "version": "HTTP/1.1",
                "headers": headers,
            },
            "payload": body[:200] if body else "",  # First 200 chars
            "size": {
                "tcp_header": 20,
                "ip_header": 20,
                "http_header": http_header_size,
                "payload": payload_size,
                "total": 20 + 20 + http_header_size + payload_size
            }
        }
        
        self.packets.append(packet)
        self._update_stats(packet)
        return packet
    
    def capture_http_response(self, status_code, response_body, server_ip="127.0.0.1", client_ip="127.0.0.1"):
        """Capture an HTTP response."""
        self.packet_counter += 1
        
        payload_size = len(response_body) if response_body else 0
        
        packet = {
            "number": self.packet_counter,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "protocol": "HTTP",
            "tcp_layer": {
                "src_ip": server_ip,
                "dest_ip": client_ip,
                "src_port": 5050,
                "dest_port": 54321 + ((self.packet_counter - 1) % 100),
                "seq_number": (self.packet_counter * 1000) % (2**32),
                "ack_number": ((self.packet_counter + 1) * 1000) % (2**32),
                "flags": "PSH,ACK"
            },
            "http_layer": {
                "status": status_code,
                "status_text": self._get_status_text(status_code),
                "version": "HTTP/1.1",
                "headers": {
                    "Content-Type": "application/json",
                    "Content-Length": str(payload_size),
                    "Connection": "keep-alive"
                }
            },
            "payload": response_body[:200] if response_body else "",
            "size": {
                "tcp_header": 20,
                "ip_header": 20,
                "http_header": 150,
                "payload": payload_size,
                "total": 20 + 20 + 150 + payload_size
            }
        }
        
        self.packets.append(packet)
        self._update_stats(packet)
        return packet
    
    def _update_stats(self, packet):
        """Update packet statistics."""
        self.stats["total_packets"] += 1
        self.stats["total_bytes"] += packet["size"]["total"]
        
        # Protocol stats
        proto = packet["protocol"]
        self.stats["protocols"][proto] = self.stats["protocols"].get(proto, 0) + 1
        
        # IP stats
        src_ip = packet["tcp_layer"]["src_ip"]
        dest_ip = packet["tcp_layer"]["dest_ip"]
        self.stats["source_ips"][src_ip] = self.stats["source_ips"].get(src_ip, 0) + 1
        self.stats["dest_ips"][dest_ip] = self.stats["dest_ips"].get(dest_ip, 0) + 1
        
        # Port stats
        ports = f"{packet['tcp_layer']['src_port']}->{packet['tcp_layer']['dest_port']}"
        self.stats["ports"][ports] = self.stats["ports"].get(ports, 0) + 1
    
    def get_packets(self, limit=50):
        """Return captured packets."""
        return list(self.packets)[-limit:]
    
    def get_stats(self):
        """Return packet statistics."""
        return {
            **self.stats,
            "average_packet_size": round(self.stats["total_bytes"] / max(self.stats["total_packets"], 1), 2)
        }
    
    def filter_packets(self, filter_type, filter_value):
        """Filter packets like Wireshark filters (ip.src, tcp.port, etc.)."""
        filtered = []
        for pkt in self.packets:
            if filter_type == "ip.src":
                if pkt["tcp_layer"]["src_ip"] == filter_value:
                    filtered.append(pkt)
            elif filter_type == "ip.dst":
                if pkt["tcp_layer"]["dest_ip"] == filter_value:
                    filtered.append(pkt)
            elif filter_type == "tcp.port":
                if pkt["tcp_layer"]["src_port"] == int(filter_value) or pkt["tcp_layer"]["dest_port"] == int(filter_value):
                    filtered.append(pkt)
            elif filter_type == "http.method":
                if "http_layer" in pkt and pkt["http_layer"].get("method") == filter_value:
                    filtered.append(pkt)
        
        return filtered
    
    def export_pcap_text(self):
        """Export packets in tcpdump/Wireshark text format."""
        output = []
        output.append("=" * 80)
        output.append("Packet Capture Export (Vehicle BlackBox Network Analysis)")
        output.append("=" * 80)
        output.append("")
        
        for pkt in self.packets:
            output.append(f"Frame {pkt['number']}: {pkt['size']['total']} bytes on wire")
            output.append(f"  Timestamp: {pkt['timestamp']}")
            
            tcp = pkt["tcp_layer"]
            output.append(f"  IP Header:")
            output.append(f"    Source: {tcp['src_ip']}")
            output.append(f"    Destination: {tcp['dest_ip']}")
            output.append(f"  TCP Header:")
            output.append(f"    Source Port: {tcp['src_port']}")
            output.append(f"    Destination Port: {tcp['dest_port']}")
            output.append(f"    Sequence: {tcp['seq_number']}")
            output.append(f"    Acknowledgement: {tcp['ack_number']}")
            output.append(f"    Flags: {tcp['flags']}")
            
            if "http_layer" in pkt:
                http = pkt["http_layer"]
                if "method" in http:
                    output.append(f"  HTTP Request:")
                    output.append(f"    Method: {http['method']}")
                    output.append(f"    URI: {http['uri']}")
                else:
                    output.append(f"  HTTP Response:")
                    output.append(f"    Status: {http['status']} {http['status_text']}")
            
            if pkt["payload"]:
                output.append(f"  Payload: {pkt['payload'][:100]}...")
            output.append("")
        
        return "\n".join(output)
    
    def _get_status_text(self, code):
        """Get HTTP status text."""
        statuses = {
            200: "OK",
            201: "Created",
            400: "Bad Request",
            401: "Unauthorized",
            404: "Not Found",
            500: "Internal Server Error"
        }
        return statuses.get(code, "Unknown")


# Global instance
packet_analyzer = PacketAnalyzer()
