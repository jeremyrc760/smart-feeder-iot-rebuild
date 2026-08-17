from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from iot_clients.azure_iot_hub_client import AzureIoTHubClient
from iot_clients.console_client import ConsoleIoTClient
from sensors.mock_sensors import MockSensorFactory
from services.telemetry_service import TelemetryService


def build_iot_client():
    client_name = os.getenv("IOT_CLIENT", "console").lower()
    if client_name == "azure":
        connection_string = os.getenv("AZURE_IOT_HUB_DEVICE_CONNECTION_STRING", "")
        return AzureIoTHubClient(connection_string)
    return ConsoleIoTClient()


def main() -> None:
    sensors = MockSensorFactory()
    iot_client = build_iot_client()
    service = TelemetryService(
        device_id=os.getenv("DEVICE_ID", "pi-feeder-sim-01"),
        sensors=sensors,
        iot_client=iot_client,
        interval_seconds=int(os.getenv("TELEMETRY_INTERVAL_SECONDS", "3")),
    )
    try:
        service.run_forever()
    except KeyboardInterrupt:
        print("\nDevice telemetry stopped.")
    finally:
        close = getattr(iot_client, "close", None)
        if close:
            close()


if __name__ == "__main__":
    main()
