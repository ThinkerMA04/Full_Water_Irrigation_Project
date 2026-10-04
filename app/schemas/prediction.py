from pydantic import BaseModel, ConfigDict, Field


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    soil_moisture: float = Field(..., ge=0, le=1000)
    temperature: float = Field(..., ge=-20, le=60)
    humidity: float = Field(..., ge=0, le=100)


class PredictionResponse(BaseModel):
    pump_on: bool
    confidence: float = Field(..., ge=0, le=1)
    model_loaded: bool = True