from __future__ import annotations

import random

from sensors.base import EnvironmentReading, WaterReading


class MockSensorFactory:
    """Generate realistic sensor data when Raspberry Pi hardware is unavailable."""

    def read_environment(self) -> EnvironmentReading:
        return EnvironmentReading(
            temperature_c=round(random.uniform(20.0, 28.0), 1),
            humidity_pct=round(random.uniform(35.0, 60.0), 1),
        )

    def read_water(self) -> WaterReading:
        return WaterReading(
            level_pct=round(random.uniform(45.0, 90.0), 1),
        )
