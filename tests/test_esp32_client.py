import asyncio
import json

import httpx

from app.integrations import esp32_client

REAL_ASYNC_CLIENT = httpx.AsyncClient


class MockEsp32Client:
    last_request: httpx.Request | None = None

    def __init__(self, *args, **kwargs):
        def handler(request: httpx.Request) -> httpx.Response:
            MockEsp32Client.last_request = request
            return httpx.Response(200, json={"ok": True})

        self.client = REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler))

    async def __aenter__(self):
        return self.client

    async def __aexit__(self, *args):
        await self.client.aclose()


def test_set_pump_state_posts_command(monkeypatch) -> None:
    monkeypatch.setenv("ESP32_PUMP_URL", "http://esp32.local/api/v1/pump")
    mock_client = MockEsp32Client()
    monkeypatch.setattr(esp32_client, "get_http_client", lambda: mock_client.client)

    result = asyncio.run(
        esp32_client.set_pump_state(
            device_id="esp32-01",
            state="ON",
            duration_seconds=120,
        )
    )

    assert result is True
    assert MockEsp32Client.last_request is not None
    assert json.loads(MockEsp32Client.last_request.content) == {
        "device_id": "esp32-01",
        "state": "ON",
        "duration_seconds": 120,
    }
