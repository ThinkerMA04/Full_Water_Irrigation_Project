from datetime import datetime

from app.schemas.hardware import HardwareLatestResponse
from app.schemas.weather import WeatherCurrent
from app.services.decision_service import DecisionService


class StubPredictor:
    def __init__(self, result: int) -> None:
        self.result = result

    def predict_with_confidence(self, features: dict[str, float]) -> tuple[int, float]:
        assert set(features) == {"soil_moisture", "humidity", "temperature"}
        return self.result, 0.91


def hardware() -> HardwareLatestResponse:
    return HardwareLatestResponse(
        device_id="esp32-01",
        soil_moisture=20,
        temperature=30,
        humidity=60,
        timestamp=datetime.now(),
    )


def weather(rain_probability: float, rainfall: float) -> WeatherCurrent:
    return WeatherCurrent(
        forecast_time=datetime.now(),
        rain_probability=rain_probability,
        expected_rainfall_mm=rainfall,
        forecast_temperature=30,
        forecast_humidity=60,
        weather_condition="Clear",
    )


def test_rain_delays_ml_requested_watering() -> None:
    result = DecisionService().evaluate(
        hardware(), weather(90, 6), StubPredictor(result=1)
    )

    assert result.ml_prediction is True
    assert result.final_decision == "DELAY"
    assert result.pump_state == "OFF"


def test_clear_weather_allows_ml_requested_watering() -> None:
    result = DecisionService().evaluate(
        hardware(), weather(10, 0), StubPredictor(result=1)
    )

    assert result.final_decision == "RUN"
    assert result.pump_state == "ON"