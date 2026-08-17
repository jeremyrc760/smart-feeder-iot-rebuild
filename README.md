# Smart Feeder IoT Rebuild

A lightweight rebuild of a Raspberry Pi smart feeder IoT workflow.

The project is built in phases:

1. Mock Raspberry Pi device telemetry.
2. Publish telemetry to Azure IoT Hub over MQTT through the Azure IoT Device SDK.
3. Process telemetry with Azure Functions.
4. Store latest state and events in Azure Table Storage.
5. Display device status in a simple frontend dashboard.
6. Send commands such as `feedNow` back to the device through Azure IoT Hub direct methods.

## Phase 1

Run the local mock device:

```bash
cd device
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python src/main.py
```

Expected output: one telemetry JSON payload every few seconds.

## Device Code Structure

```text
device/src/
├── main.py                         # starts the mock device loop
├── sensors/                        # input layer
│   ├── base.py                     # sensor interfaces and reading models
│   └── mock_sensors.py             # factory-generated mock readings
├── services/
│   └── telemetry_service.py        # builds telemetry JSON payloads
├── iot_clients/                    # output layer
│   ├── base.py                     # IoT client interface
│   └── console_client.py           # local client that prints JSON
└── utils/
    └── time.py
```

The `TelemetryService` does not know whether telemetry is printed locally or sent to Azure IoT Hub. It only calls `iot_client.send_telemetry(payload)`. This keeps Phase 2 simple: add an Azure IoT Hub client and swap it in.

## Local Command Demo

Simulate a frontend `feedNow` command reaching the device:

```bash
PYTHONPATH=device/src python3 device/scripts/command_demo.py
```

Expected output:

- `FEED_DISPENSED` event.
- `feedNow` ack with `status: ok`.

## Azure IoT Hub Mode

The device can run in two output modes:

```text
IOT_CLIENT=console  # local development, prints JSON
IOT_CLIENT=azure    # sends JSON to Azure IoT Hub
```

Install device dependencies before Azure mode:

```bash
cd device
pip install -r requirements.txt
```

Run with Azure IoT Hub:

```bash
cd ..
export IOT_CLIENT=azure
export AZURE_IOT_HUB_DEVICE_CONNECTION_STRING='HostName=...;DeviceId=...;SharedAccessKey=...'
PYTHONPATH=device/src python3 device/src/main.py
```

The Azure client sends telemetry, events, and command acknowledgments as JSON device-to-cloud messages. The Azure IoT Device SDK handles the IoT Hub connection and transport details, including MQTT support.

## Azure IoT Network Note

The Azure IoT client defaults to WebSockets (`AZURE_IOT_USE_WEBSOCKETS=true`) so local development can use HTTPS port 443 instead of raw MQTT port 8883, which is sometimes blocked on school or corporate networks.

## Local Environment File

Instead of exporting variables every time, create a local `.env` file:

```bash
cd device
cp .env.example .env
```

Edit `device/.env` and set:

```text
IOT_CLIENT=azure
AZURE_IOT_USE_WEBSOCKETS=true
AZURE_IOT_HUB_DEVICE_CONNECTION_STRING=your-device-connection-string
```

Then run from the project root:

```bash
PYTHONPATH=device/src python3 device/src/main.py
```

The `.env` file is ignored by git because it contains secrets.

## Docker Compose

The first containerized version keeps the architecture simple:

```text
device-simulator container -> Azure IoT Hub
frontend container         -> Azure Functions HTTP API
azurite container          -> local Table Storage emulator
Azure Function             -> still runs locally with func start
```

Services in `docker-compose.yml`:

- `azurite`: local Azure Storage emulator for Table Storage.
- `device-simulator`: Python mock Raspberry Pi runtime that sends telemetry to Azure IoT Hub.
- `frontend`: production-built React dashboard served by Nginx on port `8080`.

Before running Compose, stop any local processes that already use these ports:

- Azurite on `10000`, `10001`, `10002`.
- Frontend dev server on `5173` is optional; Compose uses `8080`.
- Local device simulator, to avoid sending duplicate telemetry.

Run the containerized local stack:

```bash
docker compose up --build
```

Keep Azure Functions running separately:

```bash
cd backend/azure-functions
source .venv/bin/activate
func start
```

Open the containerized frontend:

```text
http://localhost:8080
```

The frontend image is built with:

```text
VITE_API_BASE_URL=http://localhost:7071/api
VITE_DEVICE_ID=pi-feeder-sim-01
```

The device image does not bake secrets into the image. It reads `device/.env` at container runtime through Docker Compose.

## GitHub Actions CI/CD

The repository includes a GitHub Actions workflow for Docker image publishing:

```text
.github/workflows/docker-build-push.yml
```

The workflow builds `linux/amd64` images so they can run on Azure Container Apps, then pushes both images to Azure Container Registry:

```text
smartfeederacryinr19.azurecr.io/smart-feeder-device-simulator
smartfeederacryinr19.azurecr.io/smart-feeder-frontend
```

Required GitHub repository secrets:

```text
ACR_USERNAME
ACR_PASSWORD
```

Optional GitHub repository variables:

```text
FRONTEND_API_BASE_URL
FRONTEND_DEVICE_ID
```

The workflow runs on pushes to `main` and can also be started manually with `workflow_dispatch`.
