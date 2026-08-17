from __future__ import annotations

from actuators.feeder import MockFeeder
from commands.handler import CommandHandler
from iot_clients.console_client import ConsoleIoTClient


def main() -> None:
    iot_client = ConsoleIoTClient()
    handler = CommandHandler(
        device_id="pi-feeder-sim-01",
        feeder=MockFeeder(),
        iot_client=iot_client,
    )
    command = {"command": "feedNow"}
    ack = handler.handle(command)
    iot_client.send_ack(ack)


if __name__ == "__main__":
    main()
