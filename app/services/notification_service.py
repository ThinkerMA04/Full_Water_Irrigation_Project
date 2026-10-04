from app.integrations.telegram_client import send_decision_notification
from app.schemas.decision import DecisionResponse


async def notify_decision(decision: DecisionResponse) -> None:
    await send_decision_notification(decision)
