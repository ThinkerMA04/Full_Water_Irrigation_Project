import os

import httpx

from app.integrations.http_client import get_http_client
from app.schemas.decision import DecisionResponse

TELEGRAM_API_URL = "https://api.telegram.org"


async def send_decision_notification(decision: DecisionResponse) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return

    message = (
        f"Irrigation decision for {decision.device_id}: {decision.final_decision}\n"
        f"Pump: {decision.pump_state}\n"
        f"ML prediction: {'YES' if decision.ml_prediction else 'NO'}\n"
        f"Confidence: {decision.confidence if decision.confidence is not None else 'N/A'}\n"
        f"Rain probability: {decision.rain_probability:.1f}%\n"
        f"Expected rainfall: {decision.expected_rainfall_mm:.1f} mm\n"
        f"Reason: {decision.reason}\n"
        f"Command sent: {decision.pump_command_sent}\n"
    )

    try:
        response = await get_http_client().post(
            f"{TELEGRAM_API_URL}/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": message},
            timeout=10.0,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        return
