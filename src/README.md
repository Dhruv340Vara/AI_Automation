# AI Automation System

An in-development Android and Python-based automation project. The system uses a **Flask backend** to expose API endpoints and a companion **native Android application** to access selected device features through Android APIs.

> **Project status:** Under Development  
> This README documents the functionality currently integrated and tested. Other modules and routes in the repository may be experimental, incomplete, or awaiting Android integration.

## Table of Contents
- [Overview](#overview)
- [Current Working Features](#current-working-features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Backend Setup](#backend-setup)
- [Android App Setup](#android-app-setup)
- [API Reference](#api-reference)
- [API Testing](#api-testing)
- [Screenshots](#screenshots)
- [Security Notes](#security-notes)
- [Limitations and Future Work](#limitations-and-future-work)

## Overview

AI Automation System connects a Python automation backend with an Android device. The backend receives API requests, creates device-action requests where required, and communicates with the Android app. The Android app polls the backend for pending requests, performs supported actions using native Android APIs, and sends results back.

The current development focus is moving device operations from Termux-based commands to native Android implementations.

## Current Working Features

The following Android integrations have been implemented and tested:

| Feature | Description | Status |
|---|---|---|
| Battery information | Retrieves battery information from Android and returns it through the Flask API. | Implemented and tested |
| Torch control | Turns the phone flashlight on, off, or toggles its state using Android Camera APIs. | Implemented and tested |
| Device information | Retrieves manufacturer, model, Android version, SDK, device, board, hardware and kernel information. | Implemented and tested |
| Camera | Android camera preview and local photo capture screen. | Basic app functionality; backend upload integration pending |

Other modules in `modules/` and routes in `routes/` are part of the wider project, but are not represented as completed Android integrations here.

## Architecture

```text
             API Client / Postman
                      |
                      v
              Python Flask Server
                 (Port 5000)
                      |
             Pending request queue
                      |
          <HTTP polling / response>
                      |
                      v
             Native Android App
                      |
          Android platform APIs
                      |
          Battery / Torch / Device
                      |
                JSON response
                      |
                      v
              Python Flask Server
                      |
                API response
```

### Main components
- **Flask backend:** Defines API routes and manages pending device requests.
- **Android application:** Polls the backend, performs supported native device operations, and submits results.
- **Request-response flow:** The backend waits for the Android app to complete a pending request and return the result.

## Technology Stack

### Backend
- Python
- Flask
- REST-style HTTP APIs
- JSON request and response payloads

### Android
- Java
- Android SDK
- Android Camera APIs
- Android battery and build/device information APIs

## Project Structure

The Python backend is under `src/`. The Android application is maintained in a separate Android Studio project/repository.

```text
AI_Automation/
└── src/
    ├── server.py
    ├── requirements.txt
    ├── config.py
    ├── modules/             # Feature and automation modules
    ├── routes/              # Flask API endpoints
    ├── services/            # Shared backend services
    ├── automation/          # Automation engine components
    ├── fastapi_routes/      # Separate FastAPI route experiments
    ├── data/                # Runtime data
    ├── memory/              # Memory storage
    └── tests/               # Test files
```

## Requirements

- Python 3
- `pip`
- Android phone running a compatible Android version
- Android Studio for building/running the companion app
- Computer and phone connected to the same network for local API testing

Install the Python dependencies listed in `src/requirements.txt`.

## Backend Setup

Move into the backend source directory:

```bash
cd /path/to/AI_Automation/src
```

Create and activate a virtual environment:

```bash
python3 -m venv ai_env
source ai_env/bin/activate
```

Install dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Start the Flask server:

```bash
python server.py
```

The development server listens on port `5000`. To verify that it is running, open `http://127.0.0.1:5000/`.

Expected response:

```json
{
  "project": "AI Automation Server",
  "version": "1.0",
  "status": "Running"
}
```

For phone-to-computer communication, configure the Android app with the computer's current local network IP address and port `5000`. The IP address can change when reconnecting to a network.

## Android App Setup

1. Open the Android project in Android Studio.
2. Allow Gradle sync to complete.
3. Connect an Android device with USB debugging enabled, or use a supported emulator.
4. Confirm that the Flask backend is running and reachable from the phone.
5. Configure the backend base URL in the app's API settings.
6. Run the application and grant the permissions requested by Android.

The backend URL should use the computer's LAN IP address, for example:

```text
http://192.168.x.x:5000
```

Replace the example address with the computer's actual IP address. Do not use `127.0.0.1` as the backend address on a physical phone; on the phone, that address refers to the phone itself.

## API Reference

The following endpoints belong to the currently tested Android request-response integrations.

### 1. Battery Information

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/battery` | Requests battery information and waits for the Android app's response. |
| GET | `/battery/pending` | Android app checks for a pending battery request. |
| POST | `/battery` | Android app submits the battery information. |

Example:

```bash
curl http://127.0.0.1:5000/battery
```

The Android app must be running and polling the backend for the request to complete.

### 2. Torch Control

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/torch` | Requests an on, off, or toggle action. |
| GET | `/torch/pending` | Android app checks for a pending torch request. |
| POST | `/torch/response` | Android app submits the action result. |

Example requests:

```bash
curl -X POST http://127.0.0.1:5000/torch \
  -H "Content-Type: application/json" \
  -d '{"action":"on"}'
```

```bash
curl -X POST http://127.0.0.1:5000/torch \
  -H "Content-Type: application/json" \
  -d '{"action":"off"}'
```

```bash
curl -X POST http://127.0.0.1:5000/torch \
  -H "Content-Type: application/json" \
  -d '{"action":"toggle"}'
```

The Android app must be running and polling for the action to be performed.

### 3. Device Information

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/device` | Requests device information and waits for the Android app's response. |
| GET | `/device/pending` | Android app checks for a pending device information request. |
| POST | `/device/response` | Android app submits device information. |

Example:

```bash
curl http://127.0.0.1:5000/device
```

The response includes device details such as manufacturer, model, Android version, SDK level, device name, board, hardware and kernel version.

> These endpoints use a request-response polling flow. A timeout can occur if the Android app is closed, polling is stopped, or the phone cannot reach the backend.

## API Testing

You can test the backend using:
- **Postman** — send requests, inspect JSON responses, and save test collections.
- **curl** — run quick terminal-based checks.

For device-dependent endpoints, keep the Android app open while sending the request. Confirm that the phone and computer can communicate over the same network.

## Screenshots

All APIs were tested using Postman.

### 1. Backend API
![Backend API](docs/screenshots/backend-api-root.png)

### 2. Battery API
![Battery API](docs/screenshots/battery-api.png)

### 3. Torch ON
![Torch ON](docs/screenshots/torch-on.png)

### 4. Torch OFF
![Torch OFF](docs/screenshots/torch-off.png)

### 5. Device Information API
![Device Info API](docs/screenshots/device-info-api.png)

Suggested repository layout:

```text
src/
└── docs/
    └── screenshots/
        ├── backend-running.png
        ├── battery-api.png
        ├── torch-on.png
        ├── torch-off.png
        ├── device-info-api.png
        └── android-app.png
```

Embed each image in this section using a relative path. Example:

```markdown
![Device information API response](docs/screenshots/device-info-api.png)
```

## Security Notes

- This project is under development and is intended for controlled local testing.
- The current Flask development server uses `debug=True`; do not expose it directly to the public internet.
- The API currently has no documented authentication layer. Do not use it on an untrusted network.
- Review and secure file-management and command-execution routes before production use.
- Do not commit passwords, API keys, private device data, or personal files to the repository.

## Limitations and Future Work

- Complete camera-to-backend photo transfer.
- Continue migrating supported device features to native Android APIs.
- Add API authentication and authorization.
- Improve error handling, logging, and network reconnection.
- Review file-operation and command-execution security.
- Improve automated test isolation and reliability.
- Add more API test screenshots and usage examples.

## Development Status

This project is actively being developed. This README distinguishes tested Android integrations from other modules that are still experimental or awaiting integration.
