from __future__ import annotations

from typing import Any


def process_device_message(payload: dict[str, Any]) -> dict[str, Any]:
    message_type = payload.get("type", "unknown")
    device_id = payload.get("device_id", "unknown-device")

    if message_type == "telemetry":
        sensors = payload.get("sensors", {})
        environment = sensors.get("environment", {})
        water = sensors.get("water", {})
        return {
            "kind": "latest_state",
            "device_id": device_id,
            "timestamp": payload.get("timestamp"),
            "temperature_c": environment.get("temperature_c"),
            "humidity_pct": environment.get("humidity_pct"),
            "water_level_pct": water.get("level_pct"),
        }

    if message_type == "event":
        return {
            "kind": "event",
            "device_id": device_id,
            "timestamp": payload.get("timestamp"),
            "event_code": payload.get("event_code"),
            "severity": payload.get("severity"),
            "message": payload.get("message"),
        }

    if message_type == "ack":
        return {
            "kind": "ack",
            "device_id": device_id,
            "timestamp": payload.get("timestamp"),
            "command": payload.get("command"),
            "status": payload.get("status"),
            "message": payload.get("message"),
        }

    return {
        "kind": "unknown",
        "device_id": device_id,
        "payload": payload,
    }
