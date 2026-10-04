from sqlalchemy import select

from app.database.models import DecisionLog, Device, WeatherForecast
from app.database.session import SessionLocal
from app.schemas.decision import DecisionHistoryResponse, DecisionResponse
from app.schemas.weather import WeatherCurrent


def save_weather_forecast(weather: WeatherCurrent) -> None:
    with SessionLocal() as db:
        db.add(
            WeatherForecast(
                forecast_time=weather.forecast_time,
                rain_probability=weather.rain_probability,
                expected_rainfall_mm=weather.expected_rainfall_mm,
                forecast_temperature=weather.forecast_temperature,
                forecast_humidity=weather.forecast_humidity,
                weather_condition=weather.weather_condition,
            )
        )
        db.commit()


def save_decision(decision: DecisionResponse) -> None:
    with SessionLocal() as db:
        device = db.scalar(
            select(Device).where(Device.device_id == decision.device_id)
        )
        db.add(
            DecisionLog(
                device_id=device.id if device is not None else None,
                ml_prediction=decision.ml_prediction,
                soil_moisture=decision.soil_moisture,
                temperature=decision.temperature,
                humidity=decision.humidity,
                confidence=decision.confidence,
                rain_probability=decision.rain_probability,
                expected_rainfall_mm=decision.expected_rainfall_mm,
                final_decision=decision.final_decision,
                pump_state=decision.pump_state,
                reason=decision.reason,
            )
        )
        db.commit()


def get_decision_history(limit: int = 50) -> list[DecisionHistoryResponse]:
    with SessionLocal() as db:
        statement = (
            select(DecisionLog, Device.device_id)
            .outerjoin(Device, DecisionLog.device_id == Device.id)
            .order_by(DecisionLog.created_at.desc())
            .limit(limit)
        )
        return [
            DecisionHistoryResponse(
                id=log.id,
                device_id=device_id,
                created_at=log.created_at,
                ml_prediction=log.ml_prediction,
                soil_moisture=log.soil_moisture,
                temperature=log.temperature,
                humidity=log.humidity,
                confidence=log.confidence,
                rain_probability=log.rain_probability,
                expected_rainfall_mm=log.expected_rainfall_mm,
                final_decision=log.final_decision,
                pump_state=log.pump_state,
                reason=log.reason,
            )
            for log, device_id in db.execute(statement)
        ]