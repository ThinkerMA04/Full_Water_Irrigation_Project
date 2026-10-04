import logging
import asyncio

from fastapi import APIRouter, HTTPException, status

from app.schemas.hardware import HardwareLatestResponse, HardwareTelemetry, PumpCommand
from app.integrations.esp32_client import set_pump_state
from app.services.hardware_store import hardware_store
from app.services.irrigation_service import get_decision
from app.schemas.pump import PumpResponse

router = APIRouter(prefix="/hardware", tags=["hardware"])
sensor_router = APIRouter(tags=["sensor-data"])
logger = logging.getLogger(__name__)
_processing_lock = asyncio.Lock()


@router.get("/latest", response_model=HardwareLatestResponse)
async def get_hardware_latest(device_id: str) -> HardwareLatestResponse:
    latest = hardware_store.get_latest(device_id)
    if latest is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No telemetry found for device_id={device_id}",
        )
    return latest


@router.post("/telemetry", response_model=PumpResponse)
async def post_hardware_telemetry(payload: HardwareTelemetry):
    async with _processing_lock:
        hardware_store.save_telemetry(payload)
        decision = await get_decision(payload.device_id)
        return PumpResponse(pump=decision.pump_state)


@sensor_router.post("/sensor-data", response_model=PumpResponse)
async def post_sensor_data(payload: HardwareTelemetry):
    async with _processing_lock:
        hardware_store.save_telemetry(payload)
        decision = await get_decision(payload.device_id)
        return PumpResponse(pump=decision.pump_state)


@router.post("/pump")
async def control_pump(payload: PumpCommand):
    logger.info(
        "Simulator pump: device=%s state=%s duration=%s",
        payload.device_id,
        payload.state,
        payload.duration_seconds,
    )

    return {
        "ok": True,
        "device_id": payload.device_id,
        "state": payload.state,
        "duration_seconds": payload.duration_seconds,
        "mode": "simulator",
    }