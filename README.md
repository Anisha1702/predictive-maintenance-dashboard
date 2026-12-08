# Predictive Maintenance Dashboard

A beginner-friendly college demonstration of predictive maintenance using simulated industrial sensor data, a Random Forest binary classifier, a Flask dashboard, and threshold-based alerts.

## What it demonstrates

1. **Sensor ingestion:** a Python simulator continuously creates five sensor metrics (temperature, pressure, vibration, speed, and power).
2. **Machine learning:** a Random Forest classifier predicts the probability of a simulated failure within 24 hours.
3. **Dashboard:** a local web dashboard refreshes every two seconds and displays sensor values, risk probability, a trend chart, and alerts.
4. **Alerting:** an alert is created when predicted failure probability is at least 0.70. An optional webhook can receive the alert.
5. **Containerization:** Dockerfile and Compose configuration are included.

> Important: The sensor readings and historical labels are synthetic. This is an educational prototype, not a validated industrial safety system. A real deployment needs real labelled maintenance history, validation, monitoring, security, and integration with actual sensors.

## Requirements

- Windows 10/11 64-bit
- Python 3.11 or later (Python 3.14 may work if compatible package wheels are available)
- VS Code or another text editor
- Internet connection for first-time package installation

## Run locally on Windows (Command Prompt)

Open Command Prompt in this project folder and run:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

When the terminal says the server is running, open this address in Chrome:

```text
http://127.0.0.1:5000
```

Keep the terminal open while using the dashboard. To stop the server, click the terminal and press `Ctrl + C`.

If package installation fails on Python 3.14, use Python 3.12 for this project or run it with Docker.

## Try the demonstration

- Watch the five sensor values update.
- Click **Simulate machine fault**.
- Observe temperature and vibration rise, pressure fall, and failure probability change.
- When the model probability reaches 70%, an alert appears.
- Click **Return to normal** to reset the simulated readings.

## Optional webhook alert

Set an environment variable before starting the app. Replace the example with a webhook URL you control:

```bat
set ALERT_WEBHOOK_URL=https://your-webhook-url
python app.py
```

The app sends a JSON POST request when the risk exceeds the threshold. Without a webhook URL, alerts still appear in the dashboard and terminal.

## Docker

Install Docker Desktop and make sure its engine is running. In the project folder:

```bat
docker compose up --build
```

Open `http://127.0.0.1:5000`. Stop the container with:

```bat
docker compose down
```

Docker uses a Python 3.12 image to provide a consistent environment.

## Main files

- `app.py` — Flask server, simulated streaming loop, API endpoints, alert logic
- `model.py` — synthetic labelled data and Random Forest training
- `templates/index.html` — dashboard page
- `static/style.css` — dashboard styling
- `static/dashboard.js` — live refresh, chart, and demo controls
- `Dockerfile` and `compose.yaml` — container setup
- `RUNBOOK.md` — step-by-step operating instructions
