from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.hardware import HardwareLatestResponse
from app.schemas.weather import WeatherCurrent


class DecisionResponse(BaseModel):
    device_id: str
    pump_state: Literal["ON", "OFF"]
    ml_prediction: bool
    soil_moisture: float | None = None
    temperature: float | None = None
    humidity: float | None = None
    pump_command_sent: bool = False
    confidence: float | None = Field(default=None, ge=0, le=1)
    rain_probability: float | None = Field(default=None, ge=0, le=100)
    expected_rainfall_mm: float | None = Field(default=None, ge=0, le=200)
    final_decision: Literal["RUN", "DELAY"]
    reason: str


class DecisionHistoryResponse(BaseModel):
    id: int
    device_id: str | None
    created_at: datetime
    ml_prediction: bool
    soil_moisture: float | None = None
    temperature: float | None = None
    humidity: float | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    rain_probability: float | None = Field(default=None, ge=0, le=100)
    expected_rainfall_mm: float | None = Field(default=None, ge=0, le=200)
    final_decision: Literal["RUN", "DELAY"]
    pump_state: Literal["ON", "OFF"]
    reason: str