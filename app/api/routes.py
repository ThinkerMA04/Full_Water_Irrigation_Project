from fastapi import APIRouter, HTTPException, status

from app.ml.predictor import predictor
from app.schemas.decision import DecisionHistoryResponse, DecisionResponse
from app.schemas.prediction import PredictionRequest, PredictionResponse
from app.services.irrigation_service import get_decision
from app.services.prediction_store import get_decision_history

router = APIRouter(prefix="/irrigation", tags=["irrigation"])


@router.get("/history", response_model=list[DecisionHistoryResponse])
async def get_irrigation_history() -> list[DecisionHistoryResponse]:
    return get_decision_history()


@router.get("/decision/{device_id}", response_model=DecisionResponse)
async def get_irrigation_decision(device_id: str) -> DecisionResponse:
    if not predictor.is_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ML model is not loaded.",
        )

    try:
        return await get_decision(device_id)
    except LookupError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.post("/predict", response_model=PredictionResponse)
async def predict_pump(payload: PredictionRequest) -> PredictionResponse:
    if not predictor.is_loaded:
        detail = "ML model is not loaded."
        if predictor.load_error:
            detail = f"{detail} {predictor.load_error}"
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
        )
    result, confidence = predictor.predict_with_confidence(
        {
            "soil_moisture": payload.soil_moisture,
            "humidity": payload.humidity,
            "temperature": payload.temperature,
        }
    )

    return PredictionResponse(
        pump_on=bool(result),
        confidence=confidence,
        model_loaded=True,
    )
