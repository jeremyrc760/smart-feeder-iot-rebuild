from __future__ import annotations

from dataclasses import dataclass
from utils.time import utc_now_iso


@dataclass(frozen=True)
class FeederResult:
    status: str
    dispensed: bool
    timestamp: str
    message: str


class MockFeeder:
    """Simulates the servo motor that dispenses food."""

    def dispense(self) -> FeederResult:
        return FeederResult(
            status="ok",
            dispensed=True,
            timestamp=utc_now_iso(),
            message="Mock feeder dispensed one serving.",
        )
