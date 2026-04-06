"""
Daily Outfit Decision Engine — router.

GET  /outfits/daily          → generate up to 3 outfits from user's wardrobe
POST /outfits/daily/confirm  → user is wearing this outfit
POST /outfits/daily/reject   → user rejected this outfit combination
POST /outfits/daily/reject-item → user rejected a specific item in context
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.auth_service.deps import get_current_user
from shared.config.settings import settings
from shared.models.database import get_db
from shared.models.daily_signal import DailyOutfitSignal
from shared.models.user import User
from shared.models.wardrobe import WardrobeItem

from .daily_engine import WearHistory, generate_daily_outfits
from .schemas import (
    ConfirmRequest,
    DailyOutfitOut,
    DailyResponse,
    RejectItemRequest,
    RejectRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/outfits", tags=["daily"])


async def _get_weather_temp(city: str) -> float | None:
    """Fetch temperature from the weather service. Returns None on failure."""
    try:
        api_key = settings.WEATHER_API_KEY
        if not api_key:
            return None
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": city, "units": "metric", "appid": api_key},
            )
            if resp.status_code == 200:
                return resp.json()["main"]["temp"]
    except Exception:
        logger.debug("Weather fetch failed for %s", city, exc_info=True)
    return None


async def _get_weather_payload(city: str, temp: float | None) -> dict:
    """Build an OWM-compatible weather dict for the client."""
    t = temp if temp is not None else 15.0
    return {
        "main": {"temp": t, "feels_like": t - 2, "humidity": 60},
        "weather": [{"description": "clear", "icon": "01d"}],
        "wind": {"speed": 3.0},
        "name": city,
    }


async def _build_wear_history(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> WearHistory:
    """Load the last 30 days of signals for this user."""
    since = datetime.now(timezone.utc) - timedelta(days=30)
    result = await db.execute(
        select(DailyOutfitSignal)
        .where(
            DailyOutfitSignal.user_id == user_id,
            DailyOutfitSignal.created_at >= since,
        )
        .order_by(DailyOutfitSignal.created_at.desc())
        .limit(500)
    )
    signals = result.scalars().all()

    history = WearHistory()
    for sig in signals:
        ids = [x.strip() for x in sig.outfit_item_ids.split(",") if x.strip()]
        if sig.signal_type == "confirm":
            for item_id in ids:
                history.confirmed_item_ids[item_id] = sig.created_at
                history.item_confirm_counts[item_id] = history.item_confirm_counts.get(item_id, 0) + 1
            history.confirmed_outfits.append(ids)
        elif sig.signal_type == "reject":
            history.rejected_combo_hashes.add(sig.outfit_item_ids)
            for item_id in ids:
                history.item_reject_counts[item_id] = history.item_reject_counts.get(item_id, 0) + 1
                existing = history.item_reject_recency.get(item_id)
                if existing is None or sig.created_at > existing:
                    history.item_reject_recency[item_id] = sig.created_at
        elif sig.signal_type == "reject_item" and sig.rejected_item_id:
            history.rejected_item_ids.add(sig.rejected_item_id)
            rid = sig.rejected_item_id
            history.item_reject_counts[rid] = history.item_reject_counts.get(rid, 0) + 2
            history.item_reject_recency[rid] = sig.created_at

    return history


def _wardrobe_item_to_outfit_dict(items: list[WardrobeItem], outfit_idx: int) -> dict:
    """Convert wardrobe items into a dict matching OutfitModel.fromJson on the client.

    Includes ``item_ids`` — a comma-separated string of wardrobe item UUIDs
    that the client must send back in confirm/reject calls so the engine can
    match signals to real wardrobe items.
    """
    item_id_csv = ",".join(sorted(str(i.id) for i in items))
    fake_id = f"daily-{outfit_idx}-{'-'.join(str(i.id)[:8] for i in items)}"
    colors = [i.color for i in items if i.color]
    materials = [i.material for i in items if i.material]
    return {
        "id": fake_id,
        "item_ids": item_id_csv,
        "image_url": items[0].image_url if items else "",
        "style": "daily",
        "season": "all",
        "gender": "unisex",
        "description": None,
        "ai_description": None,
        "colors": colors,
        "items": [
            {
                "id": str(item.id),
                "category": item.category,
                "name": item.name,
                "image_url": item.image_url,
                "color": item.color,
                "material": item.material,
                "fit": None,
                "bounding_box": None,
                "similar_products": [],
            }
            for item in items
        ],
        "compatibility_score": None,
        "quality_score": None,
        "quality_grade": None,
        "occasion": None,
        "body_type_tags": [],
        "weather_conditions": None,
        "materials": materials,
        "is_analyzed": False,
        "is_saved": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


# -------------------------------------------------------------------------
# GET /outfits/daily
# -------------------------------------------------------------------------
@router.get("/daily", response_model=DailyResponse)
async def get_daily_outfits(
    city: str = Query("Москва"),
    persona: str | None = Query(None, description="Style persona id"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items_result = await db.execute(
        select(WardrobeItem).where(WardrobeItem.user_id == current_user.id)
    )
    wardrobe = list(items_result.scalars().all())

    temp = await _get_weather_temp(city)
    history = await _build_wear_history(db, current_user.id)

    scored = generate_daily_outfits(wardrobe, temp, history, max_outfits=3, persona_id=persona)

    outfits_out: list[DailyOutfitOut] = []
    for idx, s in enumerate(scored):
        outfits_out.append(DailyOutfitOut(
            outfit=_wardrobe_item_to_outfit_dict(s.items, idx),
            explanation=s.explanation,
            confidence_score=round(s.confidence, 2),
            improvement_suggestion=s.improvement,
        ))

    weather_payload = await _get_weather_payload(city, temp)

    return DailyResponse(
        outfits=outfits_out,
        weather=weather_payload,
        wardrobe_size=len(wardrobe),
    )


# -------------------------------------------------------------------------
# POST /outfits/daily/confirm
# -------------------------------------------------------------------------
@router.post("/daily/confirm")
async def confirm_outfit(
    body: ConfirmRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    signal = DailyOutfitSignal(
        user_id=current_user.id,
        signal_type="confirm",
        outfit_item_ids=body.outfit_id,
    )
    db.add(signal)
    return {"status": "confirmed"}


# -------------------------------------------------------------------------
# POST /outfits/daily/reject
# -------------------------------------------------------------------------
@router.post("/daily/reject")
async def reject_outfit(
    body: RejectRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    signal = DailyOutfitSignal(
        user_id=current_user.id,
        signal_type="reject",
        outfit_item_ids=body.outfit_id,
    )
    db.add(signal)
    return {"status": "rejected"}


# -------------------------------------------------------------------------
# POST /outfits/daily/reject-item
# -------------------------------------------------------------------------
@router.post("/daily/reject-item")
async def reject_item(
    body: RejectItemRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    signal = DailyOutfitSignal(
        user_id=current_user.id,
        signal_type="reject_item",
        outfit_item_ids=body.outfit_id,
        rejected_item_id=body.item_id,
    )
    db.add(signal)
    return {"status": "item_rejected"}
