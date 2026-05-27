# vehicle_simulator.py
# Simulates a vehicle black box sensor.
# Generates data every second and sends it to the Flask server via HTTP POST.

import random
import time
from datetime import datetime, timezone
import os

import requests
import paho.mqtt.client as mqtt

# HTTP server endpoint
SERVER_URL = os.environ.get('SERVER_URL', "http://127.0.0.1:5050/api/data")

# MQTT settings (optional). If MQTT_BROKER set, simulator publishes readings
# to topic `vehicle/blackbox/<client_id>` as JSON.
MQTT_BROKER = os.environ.get('MQTT_BROKER')
MQTT_PORT = int(os.environ.get('MQTT_PORT', 1883))
MQTT_CLIENT_ID = os.environ.get('MQTT_CLIENT_ID', 'simulator_client')
MQTT_TOPIC = f"vehicle/blackbox/{MQTT_CLIENT_ID}"

mqtt_client = None
if MQTT_BROKER:
    mqtt_client = mqtt.Client(MQTT_CLIENT_ID)
    try:
        mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
        mqtt_client.loop_start()
        print(f"[SIM] Connected to MQTT broker {MQTT_BROKER}:{MQTT_PORT} topic={MQTT_TOPIC}")
    except Exception as e:
        print(f"[SIM] MQTT connect failed: {e}")


def smooth_walk(current, min_val, max_val, max_step):
    """Move current value by a small random step, staying within bounds."""
    step = random.uniform(-max_step, max_step)
    next_val = current + step

    if next_val < min_val:
        next_val = min_val + abs(step)
    if next_val > max_val:
        next_val = max_val - abs(step)

    return round(next_val, 2)


def maybe_inject_anomaly(tick, speed, temperature, acceleration):
    """Every about 60 ticks, randomly inject one of three anomaly types."""
    if tick % 60 == 0 and random.random() > 0.6:
        anomaly = random.choice(["crash", "overheat", "stop"])
        if anomaly == "crash":
            acceleration = random.uniform(-10, -7.5)
            speed = random.uniform(0, 30)
        elif anomaly == "overheat":
            temperature = random.uniform(91, 100)
        elif anomaly == "stop":
            acceleration = random.uniform(-8, -5.5)
            speed = random.uniform(0, 8)

    return speed, temperature, acceleration


def run_simulator():
    speed = 60.0
    temperature = 45.0
    acceleration = 0.0
    tick = 0

    print("=" * 55)
    print("  Vehicle Black Box Simulator - Sending to Flask")
    print(f"  Server: {SERVER_URL}")
    print("  Press Ctrl+C to stop")
    print("=" * 55)

    while True:
        tick += 1

        speed = smooth_walk(speed, 0, 120, 5)
        temperature = smooth_walk(temperature, 20, 88, 2)
        acceleration = smooth_walk(acceleration, -4, 4, 1.5)

        speed, temperature, acceleration = maybe_inject_anomaly(
            tick, speed, temperature, acceleration
        )

        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "speed": round(speed, 1),
            "temperature": round(temperature, 1),
            "acceleration": round(acceleration, 2),
        }

        # Apply optional network impairment settings from env
        loss_pct = float(os.environ.get('PACKET_LOSS_PERCENT', 0))
        extra_ms = int(os.environ.get('EXTRA_LATENCY_MS', 0))

        # Drop packet with probability = loss_pct
        if loss_pct > 0 and random.random() * 100 < loss_pct:
            print(f"[Tick {tick:04d}] DROPPED (simulated {loss_pct}% loss)")
            time.sleep(1 + extra_ms / 1000.0)
            continue

        # Delay send if extra latency configured
        if extra_ms > 0:
            time.sleep(extra_ms / 1000.0)

        # Publish to MQTT if configured
        if mqtt_client:
            try:
                import json as _json
                mqtt_client.publish(MQTT_TOPIC, _json.dumps(payload), qos=1)
            except Exception:
                pass

        # Send to HTTP server (if available)
        try:
            headers = {}
            api_key = os.environ.get('API_KEY')
            if api_key:
                headers['X-API-Key'] = api_key
            response = requests.post(SERVER_URL, json=payload, timeout=3, headers=headers)
            data = response.json()

            status = "ALERT" if data.get("is_anomaly") else "OK"
            print(
                f"[Tick {tick:04d}] {status:5} | "
                f"Speed={payload['speed']:6.1f} | "
                f"Temp={payload['temperature']:5.1f} C | "
                f"Accel={payload['acceleration']:+6.2f}"
            )
            if data.get("is_anomaly"):
                print(f"           -> {data['message']}")

        except requests.exceptions.ConnectionError:
            print(f"[Tick {tick:04d}] Cannot connect to server at {SERVER_URL}")
            print("           Make sure the Flask server is running.")

        time.sleep(1)


if __name__ == "__main__":
    run_simulator()
