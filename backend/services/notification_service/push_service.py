"""
Minimal push notification delivery via FCM.
"""

import logging

import httpx
from sqlalchemy import select

logger = logging.getLogger(__name__)

FCM_SEND_URL = "https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"


class PushService:
    def __init__(
        self,
        fcm_project_id: str | None = None,
        fcm_credentials_path: str | None = None,
    ):
        self._project_id = fcm_project_id
        self._credentials_path = fcm_credentials_path

    async def _send_fcm(self, device_token: str, title: str, body: str, data: dict | None = None) -> bool:
        if not self._project_id:
            logger.warning("FCM project ID not configured, skipping push")
            return False

        url = FCM_SEND_URL.format(project_id=self._project_id)
        payload = {
            "message": {
                "token": device_token,
                "notification": {"title": title, "body": body},
                "data": {k: str(v) for k, v in (data or {}).items()},
            }
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload)
                if response.status_code == 200:
                    return True
                logger.error("FCM error %d: %s", response.status_code, response.text)
                return False
            except httpx.HTTPError as exc:
                logger.error("FCM request failed: %s", exc)
                return False

    async def send_to_user(self, user_id: str, notification: dict) -> bool:
        from shared.models.database import async_session_factory
        from shared.models.device_token import DeviceToken

        title = notification.get("title", "")
        body = notification.get("body", "")
        data = notification.get("data", {})

        logger.info("Sending notification to user %s: %s", user_id, title)

        async with async_session_factory() as db:
            result = await db.execute(
                select(DeviceToken.token).where(DeviceToken.user_id == user_id)
            )
            tokens = [row[0] for row in result.all()]

        if not tokens:
            logger.warning("No device tokens for user %s", user_id)
            return False

        sent = False
        for token in tokens:
            ok = await self._send_fcm(device_token=token, title=title, body=body, data=data)
            if ok:
                sent = True
        return sent
