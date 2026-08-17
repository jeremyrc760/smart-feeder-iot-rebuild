from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any


STATE_TABLE = "DeviceState"
EVENT_TABLE = "DeviceEvents"
AZURITE_DEVELOPMENT_CONNECTION_STRING = (
    "DefaultEndpointsProtocol=http;"
    "AccountName=devstoreaccount1;"
    "AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;"
    "BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;"
    "QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;"
    "TableEndpoint=http://127.0.0.1:10002/devstoreaccount1;"
)


def _safe_row_key(value: str) -> str:
    return value.replace(":", "-").replace(".", "-").replace("+", "-").replace("/", "-")


def _table_service():
    connection_string = os.getenv("STATE_TABLE_CONNECTION_STRING")
    if not connection_string:
        return None
    if connection_string.strip().lower() == "usedevelopmentstorage=true":
        connection_string = AZURITE_DEVELOPMENT_CONNECTION_STRING

    try:
        from azure.data.tables import TableServiceClient
    except ImportError as exc:
        raise RuntimeError(
            "azure-data-tables is not installed. Run `pip install -r requirements.txt`."
        ) from exc

    return TableServiceClient.from_connection_string(connection_string)


def save_processed_message(processed: dict[str, Any]) -> bool:
    service = _table_service()
    if service is None:
        return False

    kind = processed.get("kind")
    if kind == "latest_state":
        _save_latest_state(service, processed)
        return True

    if kind in {"event", "ack"}:
        _save_event(service, processed)
        return True

    return False


def get_latest_state(device_id: str) -> dict[str, Any] | None:
    service = _table_service()
    if service is None:
        return None

    try:
        table = service.get_table_client(STATE_TABLE)
        entity = table.get_entity(partition_key=device_id, row_key="latest")
    except Exception:
        return None

    return {
        "device_id": entity.get("device_id"),
        "timestamp": entity.get("timestamp"),
        "temperature_c": entity.get("temperature_c"),
        "humidity_pct": entity.get("humidity_pct"),
        "water_level_pct": entity.get("water_level_pct"),
        "updated_at": entity.get("updated_at"),
    }


def list_recent_events(device_id: str, limit: int = 20) -> list[dict[str, Any]]:
    service = _table_service()
    if service is None:
        return []

    try:
        table = service.get_table_client(EVENT_TABLE)
        entities = table.query_entities(
            query_filter="PartitionKey eq @device_id",
            parameters={"device_id": device_id},
        )
    except Exception:
        return []

    events = [_public_event(entity) for entity in entities]
    events.sort(key=lambda event: str(event.get("timestamp") or ""), reverse=True)
    return events[:limit]


def _save_latest_state(service: Any, processed: dict[str, Any]) -> None:
    table = service.create_table_if_not_exists(STATE_TABLE)
    device_id = str(processed.get("device_id", "unknown-device"))
    entity = {
        "PartitionKey": device_id,
        "RowKey": "latest",
        "device_id": device_id,
        "timestamp": processed.get("timestamp") or "",
        "temperature_c": processed.get("temperature_c"),
        "humidity_pct": processed.get("humidity_pct"),
        "water_level_pct": processed.get("water_level_pct"),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    table.upsert_entity(entity)


def _save_event(service: Any, processed: dict[str, Any]) -> None:
    table = service.create_table_if_not_exists(EVENT_TABLE)
    device_id = str(processed.get("device_id", "unknown-device"))
    timestamp = str(processed.get("timestamp") or datetime.now(timezone.utc).isoformat())
    event_name = str(processed.get("event_code") or processed.get("command") or processed.get("kind"))
    entity = {
        "PartitionKey": device_id,
        "RowKey": _safe_row_key(f"{timestamp}-{event_name}"),
        "device_id": device_id,
        "kind": processed.get("kind"),
        "timestamp": timestamp,
        "name": event_name,
        "severity": processed.get("severity") or "",
        "status": processed.get("status") or "",
        "message": processed.get("message") or "",
        "payload_json": json.dumps(processed),
    }
    table.create_entity(entity)


def _public_event(entity: Any) -> dict[str, Any]:
    return {
        "device_id": entity.get("device_id"),
        "kind": entity.get("kind"),
        "timestamp": entity.get("timestamp"),
        "name": entity.get("name"),
        "severity": entity.get("severity"),
        "status": entity.get("status"),
        "message": entity.get("message"),
    }
