from __future__ import annotations

from typing import Any

from actuators.feeder import MockFeeder
from iot_clients.base import IoTClient
from utils.time import utc_now_iso


class CommandHandler:
    def __init__(self, device_id: str, feeder: MockFeeder, iot_client: IoTClient):
        self.device_id = device_id
        self.feeder = feeder
        self.iot_client = iot_client

    def handle(self, command: dict[str, Any]) -> dict[str, Any]:
        command_name = command.get("command")
        if command_name == "feedNow":
            result = self.feeder.dispense()
            ack = {
                "type": "ack",
                "device_id": self.device_id,
                "command": "feedNow",
                "status": result.status,
                "timestamp": result.timestamp,
                "message": result.message,
            }
            event = {
                "type": "event",
                "event_code": "FEED_DISPENSED",
                "severity": "info",
                "device_id": self.device_id,
                "timestamp": utc_now_iso(),
                "message": result.message,
            }
            self.iot_client.send_event(event)
            return ack

        return {
            "type": "ack",
            "device_id": self.device_id,
            "command": command_name or "unknown",
            "status": "error",
            "timestamp": utc_now_iso(),
            "message": "Unsupported command.",
        }
