from __future__ import annotations

import json
import logging
import os
from typing import Any

import azure.functions as func

from processor import process_device_message
from storage import get_latest_state, list_recent_events, save_processed_message

app = func.FunctionApp()
DEFAULT_DEVICE_ID = "pi-feeder-sim-01"
DEFAULT_ALLOWED_ORIGINS = {
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
}


def response_headers(origin: str | None = None) -> dict[str, str]:
    configured = os.getenv("FRONTEND_ALLOWED_ORIGINS") or os.getenv("FRONTEND_ALLOWED_ORIGIN", "")
    allowed_origins = DEFAULT_ALLOWED_ORIGINS | {
        item.strip() for item in configured.split(",") if item.strip()
    }
    allowed_origin = origin if origin in allowed_origins else "http://localhost:5173"
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": allowed_origin,
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, x-functions-key",
    }


def parse_event_body(event: func.EventHubEvent) -> dict[str, Any]:
    body = event.get_body().decode("utf-8")
    return json.loads(body)


def request_origin(req: func.HttpRequest) -> str | None:
    return req.headers.get("Origin") or req.headers.get("origin")


def json_response(
    body: dict[str, Any] | list[dict[str, Any]],
    status_code: int = 200,
    origin: str | None = None,
) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(body),
        status_code=status_code,
        headers=response_headers(origin),
        mimetype="application/json",
    )


def empty_options_response(origin: str | None = None) -> func.HttpResponse:
    return func.HttpResponse("", status_code=204, headers=response_headers(origin))


@app.function_name(name="TelemetryProcessor")
@app.event_hub_message_trigger(
    arg_name="event",
    event_hub_name="%IOTHUB_EVENTHUB_NAME%",
    connection="IOTHUB_EVENTHUB_CONNECTION_STRING",
)
def telemetry_processor(event: func.EventHubEvent) -> None:
    payload = parse_event_body(event)
    processed = process_device_message(payload)
    logging.info("Processed IoT Hub message: %s", json.dumps(processed))
    saved = save_processed_message(processed)
    logging.info("Saved processed message to Table Storage: %s", saved)


@app.function_name(name="GetDeviceState")
@app.route(route="device-state", methods=["GET", "OPTIONS"], auth_level=func.AuthLevel.FUNCTION)
def get_device_state(req: func.HttpRequest) -> func.HttpResponse:
    origin = request_origin(req)
    if req.method == "OPTIONS":
        return empty_options_response(origin)

    device_id = req.params.get("device_id") or DEFAULT_DEVICE_ID
    state = get_latest_state(device_id)
    if state is None:
        return json_response(
            {"error": "Device state not found", "device_id": device_id},
            status_code=404,
            origin=origin,
        )

    return json_response(state, origin=origin)


@app.function_name(name="GetEvents")
@app.route(route="events", methods=["GET", "OPTIONS"], auth_level=func.AuthLevel.FUNCTION)
def get_events(req: func.HttpRequest) -> func.HttpResponse:
    origin = request_origin(req)
    if req.method == "OPTIONS":
        return empty_options_response(origin)

    device_id = req.params.get("device_id") or DEFAULT_DEVICE_ID
    try:
        limit = int(req.params.get("limit") or 20)
    except ValueError:
        limit = 20

    events = list_recent_events(device_id, limit=max(1, min(limit, 100)))
    return json_response(events, origin=origin)
