# tcp_congestion_monitor.py
# Monitors TCP Congestion Control metrics and simulates TCP behavior
# Demonstrates C373.2 - TCP Congestion Control Algorithm concepts
# Tracks: CWND, SSTHRESH, RTT, Packet Loss, Congestion state

import time
from collections import deque
from datetime import datetime, timezone

class TCPCongestionMonitor:
    """
    Simulates and monitors TCP Congestion Control states:
    - Slow Start (CWND < SSTHRESH)
    - Congestion Avoidance (CWND >= SSTHRESH)
    - Fast Recovery (after packet loss)
    """
    
    def __init__(self):
        self.cwnd = 1.0  # Congestion Window (in segments)
        self.ssthresh = 16.0  # Slow Start Threshold
        self.rwnd = 65535  # Receiver Window (from ACK)
        self.rtt = 0.05  # Round Trip Time (seconds)
        self.rto = 0.5  # Retransmission Timeout
        
        # Packet tracking
        self.packets_sent = 0
        self.packets_acked = 0
        self.packets_lost = 0
        self.duplicate_acks = 0
        
        # State tracking
        self.state = "SLOW_START"  # SLOW_START | CONGESTION_AVOIDANCE | FAST_RECOVERY
        self.congestion_detected = False
        self.congestion_time = None
        
        # History for visualization
        self.history = deque(maxlen=100)
        self.start_time = time.time()
        
    def receive_ack(self):
        """Simulate receiving an ACK packet."""
        self.packets_acked += 1
        self.duplicate_acks = 0
        
        if self.state == "SLOW_START":
            # In Slow Start: CWND += MSS (exponential growth)
            self.cwnd += 1.0
            if self.cwnd >= self.ssthresh:
                self.state = "CONGESTION_AVOIDANCE"
                
        elif self.state == "CONGESTION_AVOIDANCE":
            # In CA: CWND += 1/CWND (linear growth)
            self.cwnd += 1.0 / self.cwnd
            
        elif self.state == "FAST_RECOVERY":
            # Exit Fast Recovery
            self.ssthresh = max(self.cwnd // 2, 2)
            self.cwnd = self.ssthresh
            self.state = "CONGESTION_AVOIDANCE"
    
    def receive_duplicate_ack(self):
        """Simulate receiving a duplicate ACK."""
        self.duplicate_acks += 1
        
        if self.duplicate_acks == 3:
            # Fast Retransmit on 3 DupACKs (RFC 5681)
            self.congestion_detected = True
            self.congestion_time = datetime.now(timezone.utc).isoformat()
            self.packets_lost += 1
            
            # Fast Recovery: reduce CWND
            self.ssthresh = max(self.cwnd // 2, 2)
            self.cwnd = self.ssthresh + 3
            self.state = "FAST_RECOVERY"
    
    def detect_timeout(self):
        """Simulate RTO timeout (packet loss without duplicate ACKs)."""
        self.packets_lost += 1
        self.congestion_detected = True
        self.congestion_time = datetime.now(timezone.utc).isoformat()
        
        # Timeout: reset to Slow Start
        self.ssthresh = max(self.cwnd // 2, 2)
        self.cwnd = 1.0
        self.state = "SLOW_START"
        self.rto = min(self.rto * 2, 60)  # Exponential backoff
    
    def simulate_network_tick(self):
        """Simulate one network tick (packet send/receive cycle)."""
        # 2% chance of packet loss
        if len(self.history) % 50 == 0 and len(self.history) > 10:
            self.detect_timeout()
        elif len(self.history) % 30 == 0 and len(self.history) > 5:
            self.receive_duplicate_ack()
        else:
            self.receive_ack()
        
        self.packets_sent += 1
        
    def get_metrics(self):
        """Return current TCP congestion control metrics."""
        elapsed = time.time() - self.start_time
        
        metrics = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "elapsed_seconds": round(elapsed, 2),
            "cwnd": round(self.cwnd, 2),
            "ssthresh": round(self.ssthresh, 2),
            "rwnd": self.rwnd,
            "rtt": round(self.rtt, 4),
            "rto": round(self.rto, 2),
            "state": self.state,
            "packets_sent": self.packets_sent,
            "packets_acked": self.packets_acked,
            "packets_lost": self.packets_lost,
            "congestion_detected": self.congestion_detected,
            "congestion_time": self.congestion_time,
            "loss_rate": round(self.packets_lost / max(self.packets_sent, 1) * 100, 2),
        }
        
        self.history.append(metrics)
        self.congestion_detected = False
        return metrics
    
    def get_history(self):
        """Return metrics history for chart."""
        return list(self.history)
    
    def explain_state(self):
        """Return explanation of current TCP state."""
        explanations = {
            "SLOW_START": "Exponential growth phase - CWND doubles every RTT",
            "CONGESTION_AVOIDANCE": "Linear growth phase - CWND increases by 1 MSS per RTT",
            "FAST_RECOVERY": "After packet loss - quickly reduce CWND and recover"
        }
        return {
            "state": self.state,
            "explanation": explanations[self.state],
            "formula": self._get_cwnd_formula()
        }
    
    def _get_cwnd_formula(self):
        """Return the CWND calculation formula for current state."""
        if self.state == "SLOW_START":
            return "CWND += MSS (exponential: CWND *= 2 per RTT)"
        elif self.state == "CONGESTION_AVOIDANCE":
            return "CWND += MSS/CWND (linear: +1 MSS per RTT)"
        else:
            return f"CWND = SSTHRESH + 3 = {self.ssthresh + 3}"


# Global instance
tcp_monitor = TCPCongestionMonitor()
