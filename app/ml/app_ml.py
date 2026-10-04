from fastapi import FastAPI
from pydantic import BaseModel, Field

from .model_ml import predict_pump

app = FastAPI(
    title="AI Predictive Water Manager ML API",
    version="1.0.0",
)


class SensorData(BaseModel):
    soil_moisture: float = Field(..., ge=0, le=1000)
    temperature: float = Field(..., ge=-20, le=60)
    humidity: float = Field(..., ge=0, le=100)


@app.get("/", tags=["system"])
def home() -> dict[str, str]:
    return {"message": "AI Predictive Water Manager ML API is running"} 


@app.post("/predict", tags=["prediction"])
def predict(data: SensorData) -> dict[str, float | int | str]:
    result = predict_pump(
        data.soil_moisture,
        data.temperature,
        data.humidity,
    )

    return {
        "soil_moisture": data.soil_moisture,
        "temperature": data.temperature,
        "humidity": data.humidity,
        **result,
    }