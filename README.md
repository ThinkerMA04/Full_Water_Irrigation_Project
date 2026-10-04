# Full_Water_Irrigation_Project
The stack includes a frontend, a FastAPI backend, a machine learning model, the Open-Meteo weather API, and a Dockerized PostgreSQL database.
We built an automated Smart Irrigation System that dynamic controls plant watering using real-time IoT data and predictive analytics.
How it works:
Hardware & IoT: Used an ESP32 microcontroller with DHT11 temperature,  humidity and soil moisture sensors to track real-time conditions.
Backend & ML Integration: The backend evaluates live soil moisture data, temperature and humidity alongside predictions from a Machine Learning model and external Weather API data.
Smart Automation: Instead of simple thresholding, the system factors in current hardware inputs, forecast weather using openmetro and ml model to decide whether to activate the pump—saving water and optimizing crop health.

# Run locally

```powershell
cd C:\Files\irrgation-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATABASE_URL = "postgresql+psycopg://root:replace-me@localhost:5432/pump_predictor"
uvicorn app.main:app --reload
```

For Docker Compose, copy `.env.example` to `.env` and replace the sample
`POSTGRES_PASSWORD` with a strong, URL-safe password. `.env` is ignored by Git;
do not commit it.

Open:

- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/docs

# Add the trained model

Place the saved scikit-learn model at:

```text
app/models/water_pump_model.joblib
```

The model must expect features in this order:

```text
Soil Moisture, Temperature, Air Humidity
```

Set the weather location before starting the backend. The application uses
Open-Meteo directly, so n8n is not required:

```powershell
$env:WEATHER_LATITUDE = "19.0760"
$env:WEATHER_LONGITUDE = "72.8777"
$env:ESP32_PUMP_URL = "http://192.168.1.50/api/v1/pump"
```

The ESP32 pump endpoint must accept this JSON payload and return a successful
2xx response:

```json
{
	"device_id": "esp32-01",
	"state": "ON",
	"duration_seconds": 120
}
```

Alternatively, set `ESP32_BASE_URL`; the backend will post to
`/api/v1/pump`. If no ESP32 URL is configured, the irrigation decision returns
an error instead of pretending that the pump was switched.

The Telegram bot feature is not a part of this project. But you can add it if you want to.
Telegram notifications are optional. Set these values to enable them:

```powershell
$env:TELEGRAM_BOT_TOKEN = "your-bot-token"
$env:TELEGRAM_CHAT_ID = "your-chat-id"
```

The direct weather client maps Open-Meteo data to this application shape:

```json
{
	"forecast_time": "2026-09-16T12:00:00Z",
	"rain_probability": 90,
	"expected_rainfall_mm": 6,
	"forecast_temperature": 30,
	"forecast_humidity": 60,
	"weather_condition": "Partly Cloudy"
}
```

## Decision flow

`POST /api/v1/hardware/telemetry` accepts the complete ESP32 telemetry payload.
Soil moisture, temperature, and humidity are the available hardware values and
the only values sent to the ML model.

`GET /api/v1/weather/current` exposes only the weather values used by the
decision layer: forecast time, rain probability, expected rainfall, temperature,
humidity, and weather condition.

`GET /api/v1/irrigation/decision/{device_id}` combines the latest hardware
reading, the direct Open-Meteo response, and the ML prediction. The current
policy is:

- ML must request watering.
- Rain probability of at least 70% or forecast rainfall of at least 5 mm changes
	the final decision to `DELAY`.
- Otherwise the final decision is `RUN`.

The response includes `pump_state`, `pump_command_sent`, `ml_prediction`,
`confidence`, and a human-readable `reason`, along with the source data used in
the decision.

Email predictions are not connected yet. Add them as a separate input to the
decision service only after defining their schema, trust rules, and tests; do
not silently add them to the current three-feature model because that model was
not trained on email data.
