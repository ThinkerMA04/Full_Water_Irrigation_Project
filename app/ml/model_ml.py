
from pathlib import Path

import joblib
import pandas as pd

model_path = joblib.load(
    Path(__file__).resolve().parents[1] / "models" / "water_pump_model.joblib"
)

def predict_pump(soil_moisture, temperature, humidity):
    input_data = pd.DataFrame([{
        "Soil Moisture": soil_moisture,
        "Temperature": temperature,
        "Air Humidity": humidity
    }])

    prediction = model_path.predict(input_data)[0]

    return {
        "pump_required": int(prediction),
        "status": "Pump ON" if prediction == 1 else "Pump OFF"
    }
