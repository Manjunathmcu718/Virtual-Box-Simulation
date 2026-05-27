# anomaly_detector.py - Detects abnormal vehicle conditions

def detect_anomaly(speed, temperature, acceleration):
    """
    Returns (is_anomaly, anomaly_type, message).

    Rules:
      - Crash       : acceleration < -7 m/s^2
      - Overheating : temperature > 90 C
      - Sudden stop : acceleration < -5 AND speed < 10
    """
    if acceleration < -7:
        return (
            True,
            "crash",
            f"CRASH DETECTED! Extreme deceleration: {acceleration:.1f} m/s^2"
        )

    if temperature > 90:
        return (
            True,
            "overheating",
            f"OVERHEATING! Engine temp: {temperature:.1f} C"
        )

    if acceleration < -5 and speed < 10:
        return (
            True,
            "sudden_stop",
            f"SUDDEN STOP! Speed: {speed:.1f} km/h | Accel: {acceleration:.1f} m/s^2"
        )

    return (False, "none", "")
