# Azure Functions Backend

This backend consumes Raspberry Pi telemetry from Azure IoT Hub through the IoT Hub built-in Event Hubs-compatible endpoint.

## Function

- `TelemetryProcessor`: triggered by IoT Hub messages, parses JSON payloads, and normalizes telemetry/event/ack messages.
- `GetDeviceState`: HTTP API for the latest device sensor state.
- `GetEvents`: HTTP API for recent device events and command acknowledgments.

## Local Settings

Copy the example file and fill in values from your IoT Hub:

```bash
cd backend/azure-functions
cp local.settings.example.json local.settings.json
```

Do not commit `local.settings.json`; it contains secrets.

## Get IoT Hub Event Hub-Compatible Values

```bash
az iot hub show \
  --name smart-feeder-iot-yinr19 \
  --query properties.eventHubEndpoints.events.endpoint \
  --output tsv

az iot hub show \
  --name smart-feeder-iot-yinr19 \
  --query properties.eventHubEndpoints.events.path \
  --output tsv

az iot hub connection-string show \
  --hub-name smart-feeder-iot-yinr19 \
  --policy-name service \
  --output tsv
```

The Function trigger uses these through:

- `IOTHUB_EVENTHUB_CONNECTION_STRING`
- `IOTHUB_EVENTHUB_NAME`

## Table Storage State

The function can persist processed messages when `STATE_TABLE_CONNECTION_STRING` is configured.

Tables used:

- `DeviceState`: one latest row per device, with `RowKey=latest`.
- `DeviceEvents`: append-only event and command acknowledgment history.

For local Azurite development, add this to `local.settings.json`:

```json
"STATE_TABLE_CONNECTION_STRING": "UseDevelopmentStorage=true"
```

The backend expands this local shortcut into Azurite's Blob, Queue, and Table endpoints automatically.

Install backend dependencies before running locally:

```bash
cd backend/azure-functions
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
func start
```

## HTTP APIs

The device still sends telemetry to Azure IoT Hub using the IoT protocol path. These HTTP APIs are only for the frontend to read processed state safely.

Local endpoints:

```bash
curl "http://localhost:7071/api/device-state?device_id=pi-feeder-sim-01"
curl "http://localhost:7071/api/events?device_id=pi-feeder-sim-01&limit=10"
```

When deployed to Azure, keep these HTTP functions at function-level authorization and call them with a function key from the frontend backend/config layer.
