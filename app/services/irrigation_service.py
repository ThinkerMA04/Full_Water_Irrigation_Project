import logging

from app.integrations.weather_client import fetch_current_weather
from app.integrations.esp32_client import set_pump_state
from fastapi import HTTPException, status
from app.ml.predictor import predictor
from app.schemas.decision import DecisionResponse
from app.services.decision_service import decision_service
from app.services.hardware_store import hardware_store
from app.services.notification_service import notify_decision
from app.services.prediction_store import save_decision, save_weather_forecast

logger = logging.getLogger(__name__)


async def get_decision(device_id: str) -> DecisionResponse:
    if predictor is not None and not predictor.is_loaded:
        detail = "ML model is not loaded."
        if predictor.load_error:
            detail = f"{detail} {predictor.load_error}"
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=detail)

    hardware = hardware_store.get_latest(device_id)
    if hardware is None:
        raise LookupError(f"No telemetry found for device_id={device_id}")

    try:
        weather = await fetch_current_weather()
    except HTTPException as error:
        weather = None
        logger.warning("Weather unavailable; continuing with ML decision: %s", error.detail)
    except Exception as error:
        weather = None
        logger.exception("Weather lookup failed; continuing with ML decision: %s", error)
    if weather is not None:
        save_weather_forecast(weather)
    decision = decision_service.evaluate(hardware, weather, model=predictor)
    try:
        await set_pump_state(
            device_id=device_id,
            state=decision.pump_state,
        )
        decision.pump_command_sent = True
    except HTTPException as error:
        logger.error("Pump command failed: %s", error.detail)
        raise
    except Exception as error:
        logger.exception("Pump command failed: %s", error)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Pump command failed",
        ) from error
    finally:
        save_decision(decision)
    await notify_decision(decision)
    return decision
