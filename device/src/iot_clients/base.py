from __future__ import annotations

from typing import Any, Protocol


class IoTClient(Protocol):
    def send_telemetry(self, payload: dict[str, Any]) -> None:
        """Send one telemetry payload to the configured IoT destination."""

    def send_event(self, payload: dict[str, Any]) -> None:
        """Send one event payload to the configured IoT destination."""

    def send_ack(self, payload: dict[str, Any]) -> None:
        """Send one command acknowledgment payload to the configured IoT destination."""
