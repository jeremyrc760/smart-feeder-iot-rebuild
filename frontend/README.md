# Frontend

Simple dashboard for the smart feeder IoT rebuild.

The frontend reads processed device state from the Azure Functions HTTP API. The device telemetry path still uses Azure IoT Hub; HTTP is only used for browser-facing reads.

## Local Run

Keep these services running first:

- Azurite on ports `10000`, `10001`, and `10002`.
- Azure Functions on `http://localhost:7071`.
- Device simulator sending telemetry to Azure IoT Hub.

Then start the dashboard:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Configuration

Defaults:

```text
VITE_API_BASE_URL=http://localhost:7071/api
VITE_DEVICE_ID=pi-feeder-sim-01
```

You can override them with a local `.env` file if needed.
