# AI-Enabled Early Landslide Prediction System

Repository description: **IoT and Machine Learning-based landslide risk classification system using ESP32, soil moisture sensor, MPU6050, Python, Random Forest and Flask.**

## Project overview

This academic prototype combines an ESP32 sketch, a soil sensor reading, an MPU6050 accelerometer reading, a small labeled CSV dataset, a scikit-learn Random Forest classifier, and a Flask dashboard. The ESP32 sends two numeric values to Flask over the local network. Flask classifies the values and renders the most recently received values and risk label on the dashboard.

This is a demonstration project, not a validated landslide warning system. It requires further data collection, calibration, evaluation, and field testing before any real-world use.

## Problem statement

Landslide monitoring can involve changes in ground moisture and movement. This project demonstrates a basic way to collect two sensor-derived values and classify them into labels using a trained model. The small example dataset is not sufficient to establish real-world predictive capability.

## Objectives

- Read a soil sensor value and an MPU6050 accelerometer value with an ESP32.
- Send the readings to a Flask endpoint over Wi-Fi.
- Use a Random Forest classifier to return a risk category.
- Display the latest values and category in a simple web page.

## Implemented features

- ESP32 Wi-Fi connection and periodic HTTP GET requests to `/update`.
- Soil sensor reading from GPIO 34.
- MPU6050 initialization over I2C using SDA GPIO 14 and SCL GPIO 15.
- A value named `tilt`, computed in the sketch as `ay / 16384.0`.
- A Flask endpoint that classifies `soil` and `tilt` and keeps the latest result in process memory.
- A dashboard that displays the most recent soil value, tilt value, and risk label when the page is requested.
- A model training script that trains and saves a 100-estimator `RandomForestClassifier`.

The page does not automatically refresh, and the project does not implement notifications or persistent sensor history.

## Technologies

- ESP32 Arduino framework (C++)
- Flask
- pandas
- scikit-learn (`RandomForestClassifier`)
- joblib
- HTML and CSS
- CSV for the training examples

## Hardware components

The source code uses:

- An ESP32 development board
- A soil sensor connected to GPIO 34
- An MPU6050 connected over I2C (SDA GPIO 14, SCL GPIO 15)
- A Wi-Fi network accessible by both the ESP32 and the computer running Flask

The exact sensor module, wiring requirements, calibration, and electrical compatibility depend on the hardware used. Check the board and sensor specifications before connecting them.

## System architecture

```text
Soil sensor ──GPIO 34──┐
                       ├──> ESP32 ──HTTP GET /update──> Flask app
MPU6050 ─────I2C────────┘                              │
                                                       ├──> Random Forest model
                                                       └──> In-memory latest values
                                                                │
                                                                └──> HTML dashboard

sensor_data.csv ──> model.py ──> landslide_model.pkl ──> app.py
```

## Working methodology

1. `model.py` reads `sensor_data.csv`, trains the classifier, and writes `landslide_model.pkl`.
2. The Flask application loads the saved model when `app.py` is imported.
3. The ESP32 reads the soil input and MPU6050 motion values. Its current tilt feature is specifically the Y-axis acceleration divided by `16384.0`; this is not a calculated physical angle.
4. Every five seconds, while Wi-Fi is connected, the sketch sends `soil` and `tilt` as query parameters in an HTTP GET request.
5. `/update` validates that both parameters are finite numbers, predicts a label, and updates in-memory state.
6. Opening or refreshing `/` renders the current state in the dashboard.

The endpoint has no authentication and is intended only for a trusted local-network demonstration.

## Machine learning

The training script uses the two input columns `soil` and `tilt`, with `risk` as the label. It trains a `RandomForestClassifier` with 100 estimators and `random_state=42`. The checked-in model file is loaded by the Flask app; rerun the training script to regenerate it from the CSV.

No train/test split, cross-validation, model evaluation, or accuracy measurement is implemented. No accuracy or real-world performance claim is made.

## Dataset

`sensor_data.csv` contains six labeled examples and three columns:

| Column | Meaning in this project |
| --- | --- |
| `soil` | Numeric soil sensor value |
| `tilt` | Numeric feature corresponding to the sketch's normalized Y-axis acceleration |
| `risk` | Training label (`SAFE`, `WARNING`, or `HIGH`) |

These are only the six examples present in the repository. Their provenance, collection conditions, sensor calibration, and representativeness are not established in the project.

## Project structure

```text
ai-landslide-prediction-system/
├── .gitignore
├── README.md
├── app.py
├── landslide_model.pkl
├── model.py
├── requirements.txt
├── sensor_data.csv
├── esp32_code/
│   └── esp32_landslide/
│       └── esp32_landslide.ino
├── static/
│   └── style.css
└── templates/
    └── index.html
```

## ESP32 setup

1. Open `esp32_code/esp32_landslide/esp32_landslide.ino` in the Arduino IDE.
2. Select an ESP32 board and install/configure the ESP32 Arduino core.
3. Install or otherwise provide the `MPU6050` library that supplies `MPU6050.h`. `WiFi.h`, `HTTPClient.h`, and `Wire.h` are used by the sketch.
4. Replace `YOUR_WIFI_NAME` and `YOUR_WIFI_PASSWORD` with the Wi-Fi credentials for your test network. Do not commit real credentials.
5. Replace `YOUR_SERVER_IP` with the LAN address of the computer running Flask. The ESP32 and computer must be able to communicate on the network.
6. Wire the soil sensor output to GPIO 34 and the MPU6050 I2C lines to GPIO 14 and GPIO 15, with suitable power and ground.
7. Upload the sketch and inspect the serial monitor at 115200 baud for connection and HTTP status output.

Do not expose the Flask development server directly to the public internet.

## Python environment and installation

From the project root, create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

## Train the model

From the project root, run:

```bash
python model.py
```

The script reads `sensor_data.csv` and writes `landslide_model.pkl` in the project directory.

## Run the Flask application

From the project root, run:

```bash
python app.py
```

The app listens on `0.0.0.0:5000` so a device on the local network can reach it. Open `http://127.0.0.1:5000/` on the computer to view the dashboard. Flask debug mode is disabled. Local firewall rules may need to allow the development server on the trusted network.

To configure the ESP32 server connection, set `YOUR_SERVER_IP` in the sketch to the computer's reachable local-network IPv4 address. Do not use `127.0.0.1` in the ESP32 sketch, because that address would refer to the ESP32 itself.

## Expected output

- The ESP32 serial monitor reports MPU6050 connection status, sensor readings, and the HTTP response code.
- A successful `/update?soil=<number>&tilt=<number>` request returns `Data Updated`.
- The dashboard shows the latest soil value, tilt value, and one predicted class label when `/` is loaded or refreshed.
- Missing, non-numeric, or non-finite query values receive an HTTP 400 response.

## Limitations

- Only six training examples are present; no validation or measured accuracy is provided.
- Sensor calibration and the meaning of the training thresholds are not documented.
- The `tilt` feature is normalized Y-axis acceleration, not an angle or validated ground-motion measurement.
- The dashboard state is in memory and resets when the process restarts.
- The dashboard does not auto-refresh; it must be reloaded to show newer values.
- The endpoint has no authentication, transport encryption, or persistent storage.
- The project has not been demonstrated here with physical hardware and is not suitable for real-world safety decisions.

## Future improvements

- Collect and document a larger, representative, labeled dataset with sensor calibration details.
- Add train/test evaluation and appropriate validation metrics before making performance claims.
- Calibrate and validate the sensor features for the intended hardware and use case.
- Add authenticated communication, input rate limiting, persistent readings, and operational logging.
- Add a safe dashboard refresh mechanism and test the complete system with hardware under controlled conditions.

## Author

Project author: add your name and GitHub profile here before publishing.
