import joblib
import pandas as pd
import logging
from pathlib import Path
from typing import Any

# Define exact feature keys required from the input dictionary
FEATURE_ORDER = ("soil_moisture", "humidity", "temperature")
logger = logging.getLogger(__name__)


class PumpPredictor:
    def __init__(self, model_path: str | Path | None = None) -> None:
        self.model_path = Path(model_path) if model_path else (
            Path(__file__).resolve().parents[1] / "models" / "water_pump_model.joblib"
        )
        self._model: Any = None
        self.load_error: Exception | None = None

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def load(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found at: {self.model_path}")

        try:
            self._model = joblib.load(self.model_path)
        except Exception as error:
            self.load_error = error
            raise RuntimeError(
                f"Failed to load model from {self.model_path}: {error}"
            ) from error

    def predict(self, features: dict[str, float]) -> int | str:
        if not self.is_loaded:
            raise RuntimeError("ML model is not loaded. Call load() first.")

        # Ensure all required input keys are present
        missing = [key for key in FEATURE_ORDER if key not in features]
        if missing:
            raise KeyError(f"Missing required feature inputs: {missing}")

        input_df = self._input_frame(features)
        logger.info("ML input values: %s", features)
        logger.info("ML input DataFrame:\n%s", input_df.to_string(index=False))

        # Predict using DataFrame to avoid UserWarning: X does not have valid feature names
        prediction = self._model.predict(input_df)[0]

        return prediction.item() if hasattr(prediction, "item") else prediction

    def predict_with_confidence(self, features: dict[str, float]) -> tuple[int | str, float | None]:
        prediction = self.predict(features)
        confidence: float | None = None

        if hasattr(self._model, "predict_proba"):
            probabilities = self._model.predict_proba(self._input_frame(features))[0]
            confidence = float(max(probabilities))

        return prediction, confidence

    def _input_frame(self, features: dict[str, float]) -> pd.DataFrame:
        missing = [key for key in FEATURE_ORDER if key not in features]
        if missing:
            raise KeyError(f"Missing required feature inputs: {missing}")

        return pd.DataFrame([{
            "Soil Moisture": features["soil_moisture"],
            "Temperature": features["temperature"],
            "Air Humidity": features["humidity"],
        }])


predictor = PumpPredictor()
if predictor.model_path.exists():
    try:
        predictor.load()
    except RuntimeError:
        # Keep the API available so prediction endpoints can report 503 details.
        pass