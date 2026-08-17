# Architecture

```text
Mock Sensors / Real Sensors
        ↓
Raspberry Pi Python Device Service
        ↓ MQTT via Azure IoT Device SDK
Azure IoT Hub
        ↓
Azure Function
        ↓
Azure Table Storage
        ↓
Frontend Dashboard
```

Command flow:

```text
Frontend → Azure Function HTTP API → Azure IoT Hub Direct Method → Raspberry Pi → Servo Motor
```

## Device Messages

The device currently emits two message types:

### Telemetry

Regular sensor readings generated every few seconds.

```json
{
  "type": "telemetry",
  "device_id": "pi-feeder-sim-01",
  "sensors": {
    "environment": {
      "temperature_c": 24.2,
      "humidity_pct": 48.5
    },
    "water": {
      "level_pct": 42.0
    }
  }
}
```

### Event

Business-level device events generated from telemetry rules. For example, if water level is below 60%, the device emits `WATER_LOW`.

```json
{
  "type": "event",
  "event_code": "WATER_LOW",
  "severity": "warning",
  "data": {
    "water_level_pct": 42.0,
    "threshold_pct": 60.0
  }
}
```

In Azure, both can be sent to IoT Hub. Azure Functions can route telemetry to state storage and route events to alert/event history.

## Device Commands

The local command demo simulates the Azure IoT Hub direct-method flow.

```text
Frontend → Azure Function → Azure IoT Hub Direct Method → Device CommandHandler → MockFeeder
```

Supported command in the current rebuild:

- `feedNow`: simulates one servo-driven feeding cycle, emits a `FEED_DISPENSED` event, and returns an `ack`.

Run locally:

```bash
PYTHONPATH=device/src python3 device/scripts/command_demo.py
```

## IoT Client Modes

The device service uses an `IoTClient` abstraction so telemetry generation is separate from message transport.

```text
TelemetryService → IoTClient → Console or Azure IoT Hub
```

Current clients:

- `ConsoleIoTClient`: prints JSON locally for development.
- `AzureIoTHubClient`: sends JSON messages to Azure IoT Hub using the Azure IoT Device SDK.

This keeps local mock development independent from cloud credentials while preserving the same telemetry/event/ack payload shape.
