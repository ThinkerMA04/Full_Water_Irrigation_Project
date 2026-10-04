import os
from typing import Literal

import httpx
from fastapi import HTTPException

from app.integrations.http_client import get_http_client

PumpState = Literal["ON", "OFF"]


def _pump_url() -> str:
    explicit_url = os.getenv("ESP32_PUMP_URL")
    if explicit_url:
        return explicit_url

    base_url = os.getenv("ESP32_BASE_URL")
    if base_url:
        return f"{base_url.rstrip('/')}/api/v1/pump"
        # return f"{base_url.rstrip('/')}/hardware/pump"
    raise HTTPException(
        status_code=503,
        detail="ESP32_PUMP_URL or ESP32_BASE_URL is not configured",
    )


async def set_pump_state(
    *,
    device_id: str,
    state: PumpState,
    duration_seconds: int = 120,
) -> bool:
    payload = {
        "device_id": device_id,
        "state": state,
        "duration_seconds": duration_seconds if state == "ON" else 0,
    }
    headers = {}
    api_key = os.getenv("ESP32_API_KEY")
    if api_key:
        headers["X-API-Key"] = api_key

    try:
        response = await get_http_client().post(
            _pump_url(),
            json=payload,
            headers=headers,
            timeout=60.0,
        )
        response.raise_for_status()
    except httpx.TimeoutException as error:
        raise HTTPException(status_code=504, detail="ESP32 pump command timed out") from error
    except httpx.HTTPError as error:
        raise HTTPException(status_code=502, detail="ESP32 pump command failed") from error

    return True
