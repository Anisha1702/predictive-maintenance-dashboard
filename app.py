import json
import os
import random
import threading
import time
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

from flask import Flask, jsonify, render_template
from model import train_model, SENSOR_COLUMNS

app = Flask(__name__)

# The model is trained on a small, generated historical dataset when the app starts.
model, model_accuracy = train_model()

DATA_LOCK = threading.Lock()
sensor_state = {
    "temperature_c": 54.0,
    "pressure_psi": 98.0,
    "vibration_mm_s": 1.4,
    "speed_rpm": 1500.0,
    "power_kw": 55.0,
}
history = []
alerts = []
fault_mode = False
fault_steps_remaining = 0
last_alert_time = 0.0

ALERT_THRESHOLD = float(os.getenv("ALERT_THRESHOLD", "0.70"))
ALERT_COOLDOWN_SECONDS = int(os.getenv("ALERT_COOLDOWN_SECONDS", "60"))
ALERT_WEBHOOK_URL = os.getenv("ALERT_WEBHOOK_URL", "").strip()


def make_sensor_reading():
    """Create one simulated sensor reading. No physical machine is connected."""
    global fault_steps_remaining, fault_mode

    with DATA_LOCK:
        if fault_steps_remaining > 0:
            fault_steps_remaining -= 1
            fault_mode = fault_steps_remaining > 0
            # Simulate a developing machine problem for the demo.
            sensor_state["temperature_c"] = min(105, sensor_state["temperature_c"] + random.uniform(1.2, 2.8))
            sensor_state["vibration_mm_s"] = min(12, sensor_state["vibration_mm_s"] + random.uniform(0.35, 0.8))
            sensor_state["pressure_psi"] = max(45, sensor_state["pressure_psi"] - random.uniform(1.5, 3.5))
            sensor_state["power_kw"] = min(110, sensor_state["power_kw"] + random.uniform(1.0, 2.5))
            sensor_state["speed_rpm"] += random.uniform(-35, 35)
        else:
            # Slowly return toward ordinary operating values.
            targets = {
                "temperature_c": 55.0,
                "pressure_psi": 98.0,
                "vibration_mm_s": 1.4,
                "speed_rpm": 1500.0,
                "power_kw": 55.0,
            }
            for key, target in targets.items():
                sensor_state[key] += (target - sensor_state[key]) * 0.12 + random.uniform(-0.7, 0.7)
            sensor_state["temperature_c"] = max(35, min(75, sensor_state["temperature_c"]))
            sensor_state["pressure_psi"] = max(80, min(115, sensor_state["pressure_psi"]))
            sensor_state["vibration_mm_s"] = max(0.4, min(3.0, sensor_state["vibration_mm_s"]))
            sensor_state["speed_rpm"] = max(1200, min(1800, sensor_state["speed_rpm"]))
            sensor_state["power_kw"] = max(35, min(75, sensor_state["power_kw"]))

        reading = {key: round(float(value), 2) for key, value in sensor_state.items()}

    probability = float(model.predict_proba([[reading[c] for c in SENSOR_COLUMNS]])[0][1])
    timestamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    result = {
        "timestamp": timestamp,
        "sensors": reading,
        "failure_probability": round(probability, 4),
        "prediction": "HIGH RISK" if probability >= ALERT_THRESHOLD else "NORMAL",
        "alert_threshold": ALERT_THRESHOLD,
    }

    with DATA_LOCK:
        history.append(result)
        if len(history) > 60:
            del history[:-60]

    maybe_send_alert(result)
    return result


def maybe_send_alert(result):
    global last_alert_time
    probability = result["failure_probability"]
    now = time.time()
    if probability < ALERT_THRESHOLD or now - last_alert_time < ALERT_COOLDOWN_SECONDS:
        return

    last_alert_time = now
    alert = {
        "timestamp": result["timestamp"],
        "message": f"Predictive maintenance warning: failure risk is {probability:.0%}. Inspect the machine.",
        "failure_probability": probability,
        "delivery": "Dashboard alert",
    }

    if ALERT_WEBHOOK_URL:
        payload = json.dumps(alert).encode("utf-8")
        request = Request(
            ALERT_WEBHOOK_URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=5) as response:
                alert["delivery"] = f"Webhook sent (HTTP {response.status})"
        except (URLError, HTTPError, TimeoutError) as exc:
            alert["delivery"] = f"Webhook failed; dashboard alert kept ({exc.__class__.__name__})"
    else:
        print("[ALERT]", alert["message"], "| Set ALERT_WEBHOOK_URL to send to a webhook.")

    with DATA_LOCK:
        alerts.insert(0, alert)
        del alerts[20:]


def simulator_loop():
    while True:
        make_sensor_reading()
        time.sleep(2)


def start_simulator():
    thread = threading.Thread(target=simulator_loop, daemon=True, name="sensor-simulator")
    thread.start()


@app.route("/")
def dashboard():
    return render_template("index.html", threshold=round(ALERT_THRESHOLD * 100))


@app.route("/api/status")
def api_status():
    with DATA_LOCK:
        latest = history[-1] if history else None
        history_copy = list(history)
        alerts_copy = list(alerts)
    return jsonify({
        "latest": latest,
        "history": history_copy,
        "alerts": alerts_copy,
        "model_accuracy": round(model_accuracy, 3),
        "threshold": ALERT_THRESHOLD,
        "simulated_data": True,
    })


@app.route("/api/test-fault", methods=["POST"])
def test_fault():
    global fault_steps_remaining, fault_mode
    with DATA_LOCK:
        fault_steps_remaining = 18
        fault_mode = True
    return jsonify({"message": "Fault simulation started. Watch the readings and risk score rise."})


@app.route("/api/normal", methods=["POST"])
def normal_mode():
    global fault_steps_remaining, fault_mode
    with DATA_LOCK:
        fault_steps_remaining = 0
        fault_mode = False
        sensor_state.update({
            "temperature_c": 55.0,
            "pressure_psi": 98.0,
            "vibration_mm_s": 1.4,
            "speed_rpm": 1500.0,
            "power_kw": 55.0,
        })
    return jsonify({"message": "Returned to normal simulated operating values."})


if __name__ == "__main__":
    start_simulator()
    print("Predictive Maintenance Dashboard: http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False, threaded=True)
