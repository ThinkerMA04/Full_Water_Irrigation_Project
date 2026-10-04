import asyncio

import httpx

from app.integrations import weather_client

REAL_ASYNC_CLIENT = httpx.AsyncClient


class MockWeatherClient:
    def __init__(self, *args, **kwargs):
        transport = httpx.MockTransport(
            lambda request: httpx.Response(
                200,
                json={
                    "daily": {
                        "time": ["2026-09-21"],
                        "precipitation_probability_max": [80],
                        "precipitation_sum": [6.2],
                        "temperature_2m_max": [31],
                        "relative_humidity_2m_max": [72],
                        "weather_code": [63],
                    }
                },
            )
        )
        self.client = REAL_ASYNC_CLIENT(transport=transport)

    async def __aenter__(self):
        return self.client

    async def __aexit__(self, *args):
        await self.client.aclose()


def test_fetch_current_weather_maps_open_meteo_response(monkeypatch) -> None:
    monkeypatch.setenv("WEATHER_LATITUDE", "19.0760")
    monkeypatch.setenv("WEATHER_LONGITUDE", "72.8777")
    mock_client = MockWeatherClient()
    monkeypatch.setattr(weather_client, "get_http_client", lambda: mock_client.client)

    result = asyncio.run(weather_client.fetch_current_weather())

    assert result.rain_probability == 80
    assert result.expected_rainfall_mm == 6.2
    assert result.forecast_temperature == 31
    assert result.forecast_humidity == 72
    assert result.weather_condition == "Moderate rain"
