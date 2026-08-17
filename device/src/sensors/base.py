from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class EnvironmentReading:
    temperature_c: float
    humidity_pct: float


@dataclass(frozen=True)
class WaterReading:
    level_pct: float


class SensorFactory(Protocol):
    def read_environment(self) -> EnvironmentReading:
        """Read temperature and humidity from an environment sensor."""

    def read_water(self) -> WaterReading:
        """Read water level percentage from a water-level sensor."""
