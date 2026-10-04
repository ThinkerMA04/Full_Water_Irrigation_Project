from datetime import datetime

from pydantic import BaseModel, Field


class WeatherCurrent(BaseModel):
    """Decision-relevant weather data exposed to the application."""

    forecast_time: datetime
    rain_probability: float = Field(..., ge=0, le=100)
    expected_rainfall_mm: float = Field(..., ge=0, le=200)
    forecast_temperature: float = Field(..., ge=-20, le=60)
    forecast_humidity: float = Field(..., ge=0, le=100)
    weather_condition: str = Field(..., min_length=2, max_length=50)