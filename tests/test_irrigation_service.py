import asyncio

import pytest
from fastapi import HTTPException

from app.schemas.decision import DecisionResponse
from app.schemas.hardware import HardwareLatestResponse
from app.schemas.weather import WeatherCurrent
from app.services import irrigation_service


def test_decision_is_saved_when_pump_command_fails(monkeypatch) -> None:
    hardware = HardwareLatestResponse(
        device_id="esp32-01",
        soil_moisture=20,
        temperature=30,
        humidity=60,
        timestamp="2026-09-22T12:00:00Z",
    )
    weather = WeatherCurrent(
        forecast_time="2026-09-22T12:00:00Z",
        rain_probability=10,
        expected_rainfall_mm=0,
        forecast_temperature=30,
        forecast_humidity=60,
        weather_condition="Clear sky",
    )
    saved: list[DecisionResponse] = []

    class HardwareStore:
        def get_latest(self, device_id: str) -> HardwareLatestResponse:
            return hardware

    async def fail_to_set_pump(**kwargs: object) -> bool:
        raise HTTPException(status_code=503, detail="pump unavailable")

    monkeypatch.setattr(irrigation_service, "hardware_store", HardwareStore())
    monkeypatch.setattr(irrigation_service, "fetch_current_weather", lambda: asyncio.sleep(0, result=weather))
    monkeypatch.setattr(irrigation_service, "save_weather_forecast", lambda value: None)
    monkeypatch.setattr(irrigation_service, "set_pump_state", fail_to_set_pump)
    monkeypatch.setattr(irrigation_service, "save_decision", saved.append)

    with pytest.raises(HTTPException, match="pump unavailable"):
        asyncio.run(irrigation_service.get_decision("esp32-01"))

    assert len(saved) == 1
    assert saved[0].device_id == "esp32-01"
    assert saved[0].pump_command_sent is False