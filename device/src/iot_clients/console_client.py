from __future__ import annotations

import json
from typing import Any


class ConsoleIoTClient:
    """Local development client that prints device messages instead of sending them to Azure."""

    def send_telemetry(self, payload: dict[str, Any]) -> None:
        print("[telemetry]")
        print(json.dumps(payload, indent=2))

    def send_event(self, payload: dict[str, Any]) -> None:
        print("[event]")
        print(json.dumps(payload, indent=2))

    def send_ack(self, payload: dict[str, Any]) -> None:
        print("[ack]")
        print(json.dumps(payload, indent=2))
