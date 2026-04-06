"""
Celery beat scheduler — single task: morning outfit-ready push notification.
"""

from __future__ import annotations

import asyncio
import logging

import httpx
from celery import Celery
from celery.schedules import crontab
from sqlalchemy import select

from shared.config.settings import settings
from shared.models.database import async_session_factory

logger = logging.getLogger(__name__)

celery_app = Celery(
    "notification_scheduler",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.beat_schedule = {
    "morning-outfit-notification": {
        "task": "notification_scheduler.send_morning_outfit_notifications",
        "schedule": crontab(hour=8, minute=0),
    },
}

celery_app.conf.timezone = "Europe/Moscow"


def _run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def _get_weather(city: str) -> dict:
    if not settings.WEATHER_API_KEY:
        return {"temperature": "?", "description": ""}
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": city, "appid": settings.WEATHER_API_KEY, "units": "metric", "lang": "ru"},
            )
            data = resp.json()
            return {
                "temperature": round(data.get("main", {}).get("temp", 0)),
                "description": data.get("weather", [{}])[0].get("description", ""),
            }
    except Exception:
        return {"temperature": "?", "description": ""}


@celery_app.task(name="notification_scheduler.send_morning_outfit_notifications")
def send_morning_outfit_notifications():
    from .push_service import PushService

    push = PushService()
    logger.info("Sending morning outfit-ready notifications")
    _run_async(_send_morning_batch(push))


async def _send_morning_batch(push):
    from shared.models.device_token import DeviceToken
    from shared.models.user import User, UserProfile

    async with async_session_factory() as db:
        result = await db.execute(
            select(User.id, UserProfile.city)
            .join(UserProfile, UserProfile.user_id == User.id, isouter=True)
            .join(DeviceToken, DeviceToken.user_id == User.id)
            .distinct(User.id)
            .order_by(User.id)
        )
        users = result.all()

        for user_id, city in users:
            city = city or "Москва"
            weather = await _get_weather(city)
            temp = weather.get("temperature", "?")
            desc = weather.get("description", "")

            title = "Your outfit for today is ready."
            body = f"{temp}°, {desc}" if desc else f"{temp}°"

            await push.send_to_user(
                user_id=str(user_id),
                notification={
                    "title": title,
                    "body": body,
                    "data": {"type": "morning_outfit"},
                },
            )
