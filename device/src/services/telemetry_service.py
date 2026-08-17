from __future__ import annotations

import time
from typing import Any

from iot_clients.base import IoTClient
from sensors.base import SensorFactory
from utils.time import utc_now_iso


class TelemetryService:
    def __init__(
        self,
        device_id: str,
        sensors: SensorFactory,
        iot_client: IoTClient,
        interval_seconds: int = 3,
        low_water_threshold_pct: float = 60.0,
    ):
        self.device_id = device_id
        self.sensors = sensors
        self.iot_client = iot_client
        self.interval_seconds = interval_seconds
        self.low_water_threshold_pct = low_water_threshold_pct

    def build_payload(self) -> dict[str, Any]:
        environment = self.sensors.read_environment()
        water = self.sensors.read_water()
        return {
            "type": "telemetry",
            "device_id": self.device_id,
            "timestamp": utc_now_iso(),
            "sensors": {
                "environment": {
                    "temperature_c": environment.temperature_c,
                    "humidity_pct": environment.humidity_pct,
                },
                "water": {
                    "level_pct": water.level_pct,
                },
            },
        }

    def build_water_low_event(self, telemetry: dict[str, Any]) -> dict[str, Any] | None:
        water_level = telemetry["sensors"]["water"]["level_pct"]
        if water_level >= self.low_water_threshold_pct:
            return None
        return {
            "type": "event",
            "event_code": "WATER_LOW",
            "severity": "warning",
            "device_id": self.device_id,
            "timestamp": utc_now_iso(),
            "message": f"Water level is low: {water_level}%",
            "data": {
                "water_level_pct": water_level,
                "threshold_pct": self.low_water_threshold_pct,
            },
        }

    def publish(self, payload: dict[str, Any]) -> None:
        self.iot_client.send_telemetry(payload)
        event = self.build_water_low_event(payload)
        if event:
            self.iot_client.send_event(event)

    def run_forever(self) -> None:
        while True:
            payload = self.build_payload()
            self.publish(payload)
            time.sleep(self.interval_seconds)
