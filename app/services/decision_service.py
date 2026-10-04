from app.ml.predictor import PumpPredictor, predictor
from app.schemas.decision import DecisionResponse
from app.schemas.hardware import HardwareLatestResponse
from app.schemas.weather import WeatherCurrent

RAIN_PROBABILITY_DELAY_THRESHOLD = 70.0
RAINFALL_DELAY_THRESHOLD_MM = 5.0


class DecisionService:
    def evaluate(
        self,
        hardware: HardwareLatestResponse,
        weather: WeatherCurrent | None,
        model: PumpPredictor = predictor,
    ) -> DecisionResponse:

        if model is None:
            ml_prediction = hardware.soil_moisture < 200
            confidence = None
        else:
            ml_result, confidence = model.predict_with_confidence(
                {
                    "soil_moisture": hardware.soil_moisture,
                    "humidity": hardware.humidity,
                    "temperature": hardware.temperature,
                }
            )
            ml_prediction = bool(ml_result)

        # Safe weather values (None if weather API failed)
        rain_probability = (
            weather.rain_probability if weather is not None else None
        )
        expected_rainfall_mm = (
            weather.expected_rainfall_mm if weather is not None else None
        )

        # Decision logic
        if not ml_prediction:
            final_decision = "DELAY"
            reason = "The ML model does not request watering."

        elif (
            weather is not None
            and (
                rain_probability >= RAIN_PROBABILITY_DELAY_THRESHOLD
                or expected_rainfall_mm >= RAINFALL_DELAY_THRESHOLD_MM
            )
        ):
            final_decision = "DELAY"
            reason = "Rain is likely or sufficient rainfall is forecast."

        elif weather is None:
            final_decision = "RUN"
            reason = "Weather unavailable. Decision based on ML prediction only."

        else:
            final_decision = "RUN"
            reason = "The ML model requests watering and no rain delay threshold is met."

        return DecisionResponse(
            device_id=hardware.device_id,
            pump_state="ON" if final_decision == "RUN" else "OFF",
            ml_prediction=ml_prediction,
            soil_moisture=hardware.soil_moisture,
            temperature=hardware.temperature,
            humidity=hardware.humidity,
            confidence=confidence,
            rain_probability=rain_probability,
            expected_rainfall_mm=expected_rainfall_mm,
            final_decision=final_decision,
            reason=reason,
        )


decision_service = DecisionService()