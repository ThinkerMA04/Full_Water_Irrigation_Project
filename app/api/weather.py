from fastapi import APIRouter

from app.integrations.weather_client import fetch_current_weather
from app.schemas.weather import WeatherCurrent

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/current", response_model=WeatherCurrent)
async def get_weather_current() -> WeatherCurrent:
    return await fetch_current_weather()
