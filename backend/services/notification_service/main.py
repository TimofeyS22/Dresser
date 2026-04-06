from __future__ import annotations

import uuid
from enum import Enum

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.auth_service.deps import get_current_user
from shared.models.database import get_db
from shared.models.device_token import DeviceToken
from shared.models.user import User

app = FastAPI(title="Dresser Notification Service")
router = APIRouter(prefix="/notifications", tags=["notifications"])


class Platform(str, Enum):
    IOS = "ios"
    ANDROID = "android"


class RegisterDeviceRequest(BaseModel):
    device_token: str
    platform: Platform


@router.post("/register-device", status_code=status.HTTP_201_CREATED)
async def register_device(
    request: RegisterDeviceRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    existing = await db.execute(
        select(DeviceToken).where(
            DeviceToken.user_id == current_user.id,
            DeviceToken.token == request.device_token,
        )
    )
    if existing.scalar_one_or_none():
        return {"status": "already_registered"}

    db.add(DeviceToken(
        user_id=current_user.id,
        token=request.device_token,
        platform=request.platform.value,
    ))
    await db.commit()
    return {"status": "registered"}


@router.delete("/unregister-device", status_code=status.HTTP_204_NO_CONTENT)
async def unregister_device(
    device_token: str = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(DeviceToken).where(
            DeviceToken.user_id == current_user.id,
            DeviceToken.token == device_token,
        )
    )
    token = result.scalar_one_or_none()
    if token:
        await db.delete(token)
        await db.commit()


app.include_router(router)
