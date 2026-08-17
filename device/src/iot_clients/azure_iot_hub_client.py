from __future__ import annotations

import json
import os
from typing import Any


class AzureIoTHubClient:
    """Azure IoT Hub device client for sending JSON messages from the device."""

    def __init__(self, connection_string: str):
        if not connection_string:
            raise ValueError("AZURE_IOT_HUB_DEVICE_CONNECTION_STRING is required for Azure mode.")

        try:
            from azure.iot.device import IoTHubDeviceClient, Message
        except ImportError as exc:
            raise RuntimeError(
                "azure-iot-device is not installed. Run `pip install -r device/requirements.txt`."
            ) from exc

        use_websockets = os.getenv("AZURE_IOT_USE_WEBSOCKETS", "true").lower() == "true"
        self._message_cls = Message
        self._client = IoTHubDeviceClient.create_from_connection_string(
            connection_string,
            websockets=use_websockets,
        )
        self._client.connect()
        print(f"Connected to Azure IoT Hub (websockets={use_websockets}).")

    def _send_json(self, payload: dict[str, Any], message_type: str) -> None:
        message = self._message_cls(json.dumps(payload))
        message.content_type = "application/json"
        message.content_encoding = "utf-8"
        message.custom_properties["messageType"] = message_type
        self._client.send_message(message)
        print(f"Sent {message_type} message to Azure IoT Hub.")

    def send_telemetry(self, payload: dict[str, Any]) -> None:
        self._send_json(payload, "telemetry")

    def send_event(self, payload: dict[str, Any]) -> None:
        self._send_json(payload, "event")

    def send_ack(self, payload: dict[str, Any]) -> None:
        self._send_json(payload, "ack")

    def close(self) -> None:
        self._client.shutdown()
