# Runbook: Predictive Maintenance Dashboard

## A. First-time setup (Windows Command Prompt)

1. Extract the project ZIP to a folder you can find, such as `Documents`.
2. Open the extracted `predictive_maintenance_dashboard` folder.
3. Click the File Explorer address bar, type `cmd`, and press Enter.
4. In Command Prompt, run these commands one at a time:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

5. Start the application:

```bat
python app.py
```

6. Open Chrome and visit `http://127.0.0.1:5000`.

## B. Daily start

1. Open the project folder.
2. Open Command Prompt in that folder.
3. Run `.venv\Scripts\activate`.
4. Run `python app.py`.
5. Open `http://127.0.0.1:5000`.

## C. Test the alert

1. Click **Simulate machine fault**.
2. Wait for the readings and model probability to update.
3. When the probability reaches 70%, check the Alert Centre.
4. Click **Return to normal** after the demonstration.

The alert cooldown is 60 seconds to prevent repeated warnings during one continuous high-risk period.

## D. Stop the application

Click the Command Prompt window running the app and press `Ctrl + C`.

## E. Docker start and stop

Start (Docker Desktop must be running):

```bat
docker compose up --build
```

Stop:

```bat
docker compose down
```

## F. Troubleshooting

- **`python` is not recognized:** Python may not be on PATH. Reopen Command Prompt after installation and try `py --version`.
- **`No module named flask` or another package:** Activate `.venv`, then run `pip install -r requirements.txt`.
- **Scikit-learn installation fails on Python 3.14:** Use Python 3.12 for this project, or use the included Docker setup.
- **Port 5000 is busy:** Close the other local Flask app, or change the port in `app.py`.
- **Dashboard does not load:** Check that the terminal still shows the Flask server running and use `http://127.0.0.1:5000`.

## G. Limitations and production considerations

This prototype uses generated sensor readings and labels. It demonstrates the architecture but does not prove real-world predictive accuracy. A production solution requires real sensor integration, correctly time-labelled failure history, model validation, missing-data handling, sensor-drift monitoring, secure alert delivery, authentication, logging, and operational testing.
