import os
from datetime import datetime, timezone

import httpx
from fastapi import HTTPException

from app.integrations.http_client import get_http_client
from app.schemas.weather import WeatherCurrent

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def _location() -> tuple[float, float]:
    try:
        return float(os.environ["WEATHER_LATITUDE"]), float(os.environ["WEATHER_LONGITUDE"])
    except (KeyError, ValueError) as error:
        raise HTTPException(
            status_code=503,
            detail="WEATHER_LATITUDE and WEATHER_LONGITUDE are not configured",
        ) from error


async def fetch_current_weather() -> WeatherCurrent:
    latitude, longitude = _location()
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": (
            "precipitation_probability_max,precipitation_sum,"
            "temperature_2m_max,relative_humidity_2m_max,weather_code"
        ),
        "forecast_days": 1,
        "timezone": "UTC",
    }

    try:
        response = await get_http_client().get(OPEN_METEO_URL, params=params)
        response.raise_for_status()
        payload = response.json()
    except httpx.TimeoutException as error:
        raise HTTPException(status_code=504, detail="weather API timed out") from error
    except (httpx.HTTPError, ValueError) as error:
        raise HTTPException(status_code=502, detail="weather API request failed") from error

    try:
        daily = payload["daily"]
        weather_code = int(daily["weather_code"][0])
        return WeatherCurrent(
            forecast_time=datetime.fromisoformat(daily["time"][0]).replace(
                tzinfo=timezone.utc
            ),
            rain_probability=float(daily["precipitation_probability_max"][0]),
            expected_rainfall_mm=float(daily["precipitation_sum"][0]),
            forecast_temperature=float(daily["temperature_2m_max"][0]),
            forecast_humidity=float(daily["relative_humidity_2m_max"][0]),
            weather_condition=WEATHER_CODES.get(weather_code, "Unknown"),
        )
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise HTTPException(status_code=502, detail="weather API returned invalid data") from error
