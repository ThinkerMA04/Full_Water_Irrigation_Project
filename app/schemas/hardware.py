from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class HardwareTelemetry(BaseModel):
    device_id: str = Field(..., min_length=3, max_length=50)
    soil_moisture: float = Field(..., ge=0, le=1000)
    temperature: float = Field(..., ge=-20, le=60)
    humidity: float = Field(..., ge=0, le=100)
    timestamp: datetime


class HardwareLatestResponse(BaseModel):
    device_id: str
    soil_moisture: float
    temperature: float
    humidity: float
    timestamp: datetime


class PumpCommand(BaseModel):
    device_id: str = Field(..., min_length=3, max_length=50)
    state: Literal["ON", "OFF"]
    duration_seconds: int = Field(..., ge=0, le=3600)

