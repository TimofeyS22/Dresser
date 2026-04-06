from __future__ import annotations

import asyncio
import json
import logging
import uuid
from collections import Counter

import boto3
import httpx
from fastapi import APIRouter, Body, Depends, File, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field
from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import FieldCondition, Filter, MatchValue, PointStruct
from sqlalchemy import delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from services.auth_service.deps import get_current_user
from shared.config.ai_client import get_llm_client, get_llm_model
from shared.config.settings import settings
from shared.models.database import get_db
from shared.models.product import MarketplaceProduct
from shared.models.user import User
from shared.models.wardrobe import Capsule, PlannedOutfit, SavedProduct, WardrobeItem
from shared.utils.affiliate import append_affiliate

logger = logging.getLogger(__name__)
router = APIRouter(tags=["wardrobe"])

llm_client = get_llm_client()

qdrant = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
PRODUCT_COLLECTION = settings.QDRANT_PRODUCT_COLLECTION

_MARKETPLACE_ONLY_FILTER = Filter(
    must_not=[FieldCondition(key="source", match=MatchValue(value="wardrobe"))]
)


async def _qdrant_search_products(
    *, query_vector: list[float], limit: int, query_filter=None
):
    if hasattr(qdrant, "search"):
        return await qdrant.search(
            collection_name=PRODUCT_COLLECTION,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=limit,
        )
    try:
        result = await qdrant.query_points(
            collection_name=PRODUCT_COLLECTION,
            query=query_vector,
            query_filter=query_filter,
            limit=limit,
        )
        return getattr(result, "points", []) or []
    except Exception as exc:
        message = str(exc).lower()
        if "not found: collection" in message or "doesn't exist" in message:
            return []
        raise


async def _embed_image_url(image_url: str) -> list[float] | None:
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{settings.EMBEDDING_GATEWAY_URL}/embed/url",
                json={"url": image_url},
            )
            resp.raise_for_status()
            payload = resp.json()
            embedding = payload.get("embedding")
            if not embedding or not isinstance(embedding, list):
                return None
            return embedding
    except Exception as exc:
        logger.warning("Wardrobe embedding gateway failed: %s", exc)
        return None


async def _upsert_wardrobe_item_embedding(
    *,
    point_id: str,
    vector: list[float],
    user_id: uuid.UUID,
    wardrobe_item_id: uuid.UUID,
    category: str,
    name: str | None,
) -> None:
    point = PointStruct(
        id=point_id,
        vector=vector,
        payload={
            "user_id": str(user_id),
            "wardrobe_item_id": str(wardrobe_item_id),
            "category": category,
            "name": name or "",
            "source": "wardrobe",
        },
    )
    await qdrant.upsert(collection_name=PRODUCT_COLLECTION, points=[point])


class WardrobeItemResponse(BaseModel):
    id: uuid.UUID
    image_url: str
    category: str
    color: str | None = None
    name: str | None = None
    material: str | None = None
    subcategory: str | None = None


class CapsuleResponse(BaseModel):
    id: uuid.UUID
    name: str
    season: str | None = None
    item_count: int
    target_count: int
    thumbnails: list[str] = []


class SavedProductResponse(BaseModel):
    id: uuid.UUID
    external_id: str
    marketplace: str
    name: str
    image_url: str
    images: list[str] = []
    price: float
    original_price: float | None = None
    rating: float | None = None
    review_count: int | None = None
    brand: str | None = None
    size: str | None = None
    in_stock: bool
    deep_link: str
    similarity_score: float | None = None
    is_saved: bool = True


@router.get("/wardrobe", response_model=list[WardrobeItemResponse])
async def wardrobe_items(
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(WardrobeItem)
        .where(WardrobeItem.user_id == current_user.id)
        .order_by(WardrobeItem.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    rows = result.scalars().all()
    return [
        WardrobeItemResponse(
            id=row.id,
            image_url=row.image_url,
            category=row.category,
            color=row.color,
            name=row.name,
            material=row.material,
            subcategory=row.subcategory,
        )
        for row in rows
    ]


@router.get("/wardrobe/capsules", response_model=list[CapsuleResponse])
async def wardrobe_capsules(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Capsule)
        .where(Capsule.user_id == current_user.id)
        .order_by(Capsule.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    capsules = result.scalars().all()
    response: list[CapsuleResponse] = []
    for capsule in capsules:
        items = capsule.items if isinstance(capsule.items, list) else []
        thumbnails = [
            str(item.get("image_url"))
            for item in items
            if isinstance(item, dict) and item.get("image_url")
        ][:4]
        item_count = len(items)
        response.append(
            CapsuleResponse(
                id=capsule.id,
                name=capsule.name,
                season=capsule.season,
                item_count=item_count,
                target_count=max(item_count, 10),
                thumbnails=thumbnails,
            )
        )
    return response


class CreateCapsuleRequest(BaseModel):
    name: str
    season: str | None = None
    style: str | None = None
    budget: str | None = None


class CapsuleDetailResponse(BaseModel):
    id: uuid.UUID
    name: str
    season: str | None = None
    description: str | None = None
    items: list[dict] = Field(default_factory=list)
    have_count: int = 0
    need_count: int = 0
    buy_suggestions: list[dict] = Field(default_factory=list)


@router.post("/wardrobe/capsules", response_model=CapsuleDetailResponse)
async def create_capsule(
    body: CreateCapsuleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    capsule = Capsule(
        user_id=current_user.id,
        name=body.name,
        season=body.season,
        items=[],
    )
    db.add(capsule)
    await db.commit()
    await db.refresh(capsule)
    return CapsuleDetailResponse(
        id=capsule.id, name=capsule.name, season=capsule.season, items=[],
    )


@router.delete("/wardrobe/capsules/{capsule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_capsule(
    capsule_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Capsule).where(Capsule.id == capsule_id, Capsule.user_id == current_user.id)
    )
    capsule = result.scalar_one_or_none()
    if not capsule:
        raise HTTPException(status_code=404, detail="Capsule not found")
    await db.delete(capsule)
    await db.commit()


@router.post("/wardrobe/capsules/generate", response_model=CapsuleDetailResponse)
async def generate_capsule(
    body: CreateCapsuleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    wardrobe_result = await db.execute(
        select(WardrobeItem).where(WardrobeItem.user_id == current_user.id)
    )
    wardrobe = list(wardrobe_result.scalars().all())

    wardrobe_desc = "\n".join(
        f"- {item.category}: {item.name or item.subcategory or '?'} ({item.color or '?'}, {item.material or '?'})"
        for item in wardrobe[:30]
    ) or "Гардероб пуст"

    gender = "unisex"
    style_prefs = []
    if current_user.profile:
        gender = current_user.profile.gender or "unisex"
        prefs = current_user.profile.style_preferences
        if isinstance(prefs, dict):
            style_prefs = prefs.get("favorite_styles", [])

    season = body.season or "all_season"
    style = body.style or (", ".join(style_prefs[:3]) if style_prefs else "casual")

    prompt = (
        f"Ты профессиональный стилист. Составь капсульный гардероб из 12–15 вещей.\n\n"
        f"Параметры:\n"
        f"- Сезон: {season}\n"
        f"- Стиль: {style}\n"
        f"- Пол: {gender}\n"
        f"- Бюджет: {body.budget or 'средний'}\n\n"
        f"Вещи пользователя:\n{wardrobe_desc}\n\n"
        f"Ответь строго в формате JSON:\n"
        f'{{"capsule_name": "название", "description": "описание", '
        f'"items": [{{"category": "верх", "name": "белая рубашка", "color": "белый", '
        f'"material": "хлопок", "have": true}}, ...]}}\n'
        f"Поле have=true если вещь уже есть в гардеробе, false если нужно докупить. "
        f"Не добавляй ничего кроме JSON."
    )

    try:
        completion = await llm_client.chat.completions.create(
            model=get_llm_model(task="capsule_builder"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2048,
        )
        raw = completion.choices[0].message.content or "{}"
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0]
        data = json.loads(raw)
    except Exception:
        data = {
            "capsule_name": body.name,
            "description": f"Капсульный гардероб на {season}",
            "items": [],
        }

    items = data.get("items", [])
    have_count = sum(1 for i in items if i.get("have"))
    need_count = sum(1 for i in items if not i.get("have"))

    buy_suggestions: list[dict] = []
    for item in items:
        if item.get("have"):
            continue
        kw = item.get("name", "")
        result = await db.execute(
            select(MarketplaceProduct)
            .where(
                or_(
                    MarketplaceProduct.name.ilike(f"%{kw}%"),
                    MarketplaceProduct.category.ilike(f"%{item.get('category', '')}%"),
                ),
                MarketplaceProduct.in_stock.is_(True),
            )
            .order_by(MarketplaceProduct.rating.desc().nullslast())
            .limit(2)
        )
        products = result.scalars().all()
        for p in products:
            buy_suggestions.append({
                "item_name": kw,
                "product_id": str(p.id),
                "name": p.name,
                "brand": p.brand,
                "price": p.price,
                "image_url": p.image_url,
                "deep_link": append_affiliate(p.deep_link or "", p.marketplace or ""),
            })

    capsule = Capsule(
        user_id=current_user.id,
        name=data.get("capsule_name", body.name),
        season=season,
        description=data.get("description"),
        items=items,
    )
    db.add(capsule)
    await db.commit()
    await db.refresh(capsule)

    return CapsuleDetailResponse(
        id=capsule.id,
        name=capsule.name,
        season=capsule.season,
        description=capsule.description,
        items=items,
        have_count=have_count,
        need_count=need_count,
        buy_suggestions=buy_suggestions,
    )


@router.get("/products/saved", response_model=list[SavedProductResponse])
async def saved_products(
    page: int = Query(1, ge=1),
    size: int = Query(30, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(MarketplaceProduct)
        .join(
            SavedProduct,
            SavedProduct.product_id == MarketplaceProduct.id,
        )
        .where(SavedProduct.user_id == current_user.id)
        .order_by(SavedProduct.saved_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    products = result.scalars().all()
    return [
        SavedProductResponse(
            id=product.id,
            external_id=product.external_id,
            marketplace=product.marketplace,
            name=product.name,
            image_url=product.image_url,
            images=[str(img) for img in (product.images or [])],
            price=product.price,
            original_price=product.original_price,
            rating=product.rating,
            review_count=product.review_count,
            brand=product.brand,
            in_stock=product.in_stock,
            deep_link=product.deep_link or "",
            is_saved=True,
        )
        for product in products
    ]


async def _classify_wardrobe_item(image_url: str) -> dict:
    """Ask LLM to classify an uploaded wardrobe item."""
    prompt = (
        "Analyze this clothing item image. Return ONLY valid JSON:\n"
        "{\n"
        '  "category": "<верхняя одежда|верх|низ|обувь|аксессуары|сумки|головные уборы|платье|комбинезон|костюм|украшения>",\n'
        '  "name": "<specific name in Russian, e.g. Джинсы прямые синие>",\n'
        '  "color": "<main color in Russian>",\n'
        '  "material": "<material in Russian if detectable, else null>",\n'
        '  "subcategory": "<specific type, e.g. кроссовки, рубашка, пальто>"\n'
        "}"
    )
    try:
        response = await llm_client.chat.completions.create(
            model=get_llm_model(task="wardrobe_classify"),
            messages=[
                {"role": "system", "content": "You are a fashion item classifier. Respond with JSON only."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                },
            ],
            temperature=0.1,
            max_tokens=300,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)
    except Exception as exc:
        logger.warning("Wardrobe item classification failed: %s", exc)
        return {}


@router.post("/wardrobe", response_model=WardrobeItemResponse, status_code=status.HTTP_201_CREATED)
async def add_wardrobe_item(
    image: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    ext = image.filename.rsplit(".", 1)[-1] if image.filename else "jpg"
    key = f"wardrobe/{current_user.id}/{uuid.uuid4().hex}.{ext}"

    s3 = boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
    )
    data = await image.read()
    await asyncio.to_thread(
        s3.put_object,
        Bucket=settings.S3_BUCKET,
        Key=key,
        Body=data,
        ContentType=image.content_type,
    )
    image_url = f"{settings.S3_ENDPOINT}/{settings.S3_BUCKET}/{key}"

    classification = await _classify_wardrobe_item(image_url)

    item_id = uuid.uuid4()
    item = WardrobeItem(
        id=item_id,
        user_id=current_user.id,
        image_url=image_url,
        category=classification.get("category", "uncategorized"),
        name=classification.get("name"),
        color=classification.get("color"),
        material=classification.get("material"),
        subcategory=classification.get("subcategory"),
    )
    try:
        embedding = await _embed_image_url(image_url)
        if embedding:
            await _upsert_wardrobe_item_embedding(
                point_id=str(item_id),
                vector=embedding,
                user_id=current_user.id,
                wardrobe_item_id=item_id,
                category=item.category,
                name=item.name,
            )
            item.embedding_id = str(item_id)
    except Exception as exc:
        logger.warning("Wardrobe item embedding upsert failed: %s", exc)

    db.add(item)
    await db.commit()
    await db.refresh(item)
    return WardrobeItemResponse(
        id=item.id,
        image_url=item.image_url,
        category=item.category,
        color=item.color,
        name=item.name,
        material=item.material,
        subcategory=item.subcategory,
    )


class PatchWardrobeItemRequest(BaseModel):
    category: str | None = None
    name: str | None = None
    color: str | None = None
    material: str | None = None
    subcategory: str | None = None


@router.patch("/wardrobe/{item_id}", response_model=WardrobeItemResponse)
async def patch_wardrobe_item(
    item_id: uuid.UUID,
    body: PatchWardrobeItemRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(WardrobeItem).where(
            WardrobeItem.id == item_id,
            WardrobeItem.user_id == current_user.id,
        )
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="Wardrobe item not found")

    if body.category is not None:
        item.category = body.category
    if body.name is not None:
        item.name = body.name
    if body.color is not None:
        item.color = body.color
    if body.material is not None:
        item.material = body.material
    if body.subcategory is not None:
        item.subcategory = body.subcategory

    await db.commit()
    await db.refresh(item)
    return WardrobeItemResponse(
        id=item.id,
        image_url=item.image_url,
        category=item.category,
        color=item.color,
        name=item.name,
        material=item.material,
        subcategory=item.subcategory,
    )


@router.get("/wardrobe/{item_id}/similar", response_model=list[SavedProductResponse])
async def similar_to_wardrobe_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(WardrobeItem).where(
            WardrobeItem.id == item_id,
            WardrobeItem.user_id == current_user.id,
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    if not item.embedding_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No embedding for this wardrobe item",
        )

    retrieved = await qdrant.retrieve(
        collection_name=PRODUCT_COLLECTION,
        ids=[str(item_id)],
    )
    if not retrieved:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Embedding not found in vector store",
        )
    raw_vec = retrieved[0].vector
    if isinstance(raw_vec, dict):
        query_vector = next(iter(raw_vec.values()))
    else:
        query_vector = raw_vec
    if not query_vector:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Embedding not found in vector store",
        )

    hits = await _qdrant_search_products(
        query_vector=query_vector,
        limit=30,
        query_filter=_MARKETPLACE_ONLY_FILTER,
    )

    scored_ids: list[tuple[uuid.UUID, float]] = []
    seen: set[uuid.UUID] = set()
    for hit in hits:
        payload = hit.payload or {}
        raw_pid = payload.get("product_id")
        if not raw_pid:
            continue
        try:
            pid = uuid.UUID(str(raw_pid))
        except (ValueError, TypeError):
            continue
        if pid in seen:
            continue
        seen.add(pid)
        score = getattr(hit, "score", None)
        scored_ids.append((pid, float(score) if score is not None else 0.0))
        if len(scored_ids) >= 10:
            break

    if not scored_ids:
        return []

    product_ids = [p for p, _ in scored_ids]
    score_by_id = {p: s for p, s in scored_ids}

    products_result = await db.execute(
        select(MarketplaceProduct).where(MarketplaceProduct.id.in_(product_ids))
    )
    by_id = {p.id: p for p in products_result.scalars().all()}

    saved_result = await db.execute(
        select(SavedProduct.product_id).where(
            SavedProduct.user_id == current_user.id,
            SavedProduct.product_id.in_(product_ids),
        )
    )
    saved_set = set(saved_result.scalars().all())

    ordered: list[SavedProductResponse] = []
    for pid in product_ids:
        product = by_id.get(pid)
        if not product:
            continue
        ordered.append(
            SavedProductResponse(
                id=product.id,
                external_id=product.external_id,
                marketplace=product.marketplace,
                name=product.name,
                image_url=product.image_url,
                images=[str(img) for img in (product.images or [])],
                price=product.price,
                original_price=product.original_price,
                rating=product.rating,
                review_count=product.review_count,
                brand=product.brand,
                in_stock=product.in_stock,
                deep_link=append_affiliate(product.deep_link or "", product.marketplace or ""),
                similarity_score=score_by_id.get(pid),
                is_saved=pid in saved_set,
            )
        )
        if len(ordered) >= 10:
            break

    return ordered


@router.delete("/wardrobe/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wardrobe_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(WardrobeItem).where(
            WardrobeItem.id == item_id,
            WardrobeItem.user_id == current_user.id,
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    await db.delete(item)
    await db.commit()


@router.post("/products/saved/{product_id}", status_code=status.HTTP_201_CREATED)
async def save_product(
    product_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = await db.get(MarketplaceProduct, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    existing = await db.execute(
        select(SavedProduct).where(
            SavedProduct.user_id == current_user.id,
            SavedProduct.product_id == product_id,
        )
    )
    if existing.scalar_one_or_none():
        return {"status": "already_saved"}
    saved = SavedProduct(
        user_id=current_user.id,
        product_id=product_id,
        price_at_save=product.price,
    )
    db.add(saved)
    await db.commit()
    return {"status": "saved"}


@router.delete("/products/saved/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unsave_product(
    product_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        delete(SavedProduct).where(
            SavedProduct.user_id == current_user.id,
            SavedProduct.product_id == product_id,
        )
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    await db.commit()


# ── Wardrobe Compose ─────────────────────────────────────────────────


class ComposeRequest(BaseModel):
    occasion: str | None = None
    season: str | None = None
    count: int = Field(3, ge=1, le=5)


class ComposeOutfitItem(BaseModel):
    wardrobe_item_id: uuid.UUID
    name: str
    category: str
    role: str | None = None


class ComposeResult(BaseModel):
    title: str
    description: str
    items: list[ComposeOutfitItem]


class ComposeResponse(BaseModel):
    status: str
    outfits: list[ComposeResult]
    wardrobe_size: int


@router.post("/wardrobe/compose", response_model=ComposeResponse)
async def compose_from_wardrobe(
    body: ComposeRequest = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """AI generates outfit combinations from the user's own wardrobe items."""
    result = await db.execute(
        select(WardrobeItem)
        .where(WardrobeItem.user_id == current_user.id)
        .order_by(WardrobeItem.created_at.desc())
    )
    items = list(result.scalars().all())
    if len(items) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Need at least 2 wardrobe items to compose an outfit",
        )

    items_desc = []
    id_map: dict[str, WardrobeItem] = {}
    for idx, item in enumerate(items):
        key = f"item_{idx}"
        id_map[key] = item
        parts = [f"id={key}", f"category={item.category}"]
        if item.name:
            parts.append(f"name={item.name}")
        if item.color:
            parts.append(f"color={item.color}")
        if item.material:
            parts.append(f"material={item.material}")
        if item.subcategory:
            parts.append(f"subcategory={item.subcategory}")
        items_desc.append(", ".join(parts))

    items_text = "\n".join(items_desc)
    occasion_text = f"\nOccasion: {body.occasion}" if body.occasion else ""
    season_text = f"\nSeason: {body.season}" if body.season else ""

    prompt = (
        f"User's wardrobe ({len(items)} items):\n{items_text}"
        f"{occasion_text}{season_text}\n\n"
        f"Create {body.count} complete outfit combinations using ONLY these items. "
        "Each outfit should:\n"
        "- Use 3-5 items from different categories\n"
        "- Have color harmony between items\n"
        "- Be appropriate for the occasion/season\n"
        "- Not repeat the same combination\n\n"
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "outfits": [\n'
        "    {\n"
        '      "title": "<outfit name in Russian>",\n'
        '      "description": "<2 sentences about why this works, in Russian>",\n'
        '      "items": [\n'
        '        {"item_id": "<item_N>", "role": "<base|mid|outer|shoes|accessory>"}\n'
        "      ]\n"
        "    }\n"
        "  ]\n"
        "}"
    )

    try:
        completion = await llm_client.chat.completions.create(
            model=get_llm_model(task="wardrobe_compose"),
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a personal stylist. Compose outfits from the user's "
                        "real wardrobe. Use item IDs exactly as provided. Focus on "
                        "color harmony, material compatibility, and occasion fit."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
            max_tokens=2000,
            response_format={"type": "json_object"},
        )
        ai_data = json.loads(completion.choices[0].message.content)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI composition failed: {exc}",
        )

    outfits: list[ComposeResult] = []
    for outfit_data in ai_data.get("outfits", [])[:body.count]:
        compose_items: list[ComposeOutfitItem] = []
        for ai_item in outfit_data.get("items", []):
            item_key = ai_item.get("item_id", "")
            wardrobe_item = id_map.get(item_key)
            if not wardrobe_item:
                continue
            compose_items.append(ComposeOutfitItem(
                wardrobe_item_id=wardrobe_item.id,
                name=wardrobe_item.name or wardrobe_item.category,
                category=wardrobe_item.category,
                role=ai_item.get("role"),
            ))
        if compose_items:
            outfits.append(ComposeResult(
                title=outfit_data.get("title", "Образ"),
                description=outfit_data.get("description", ""),
                items=compose_items,
            ))

    return ComposeResponse(
        status="ok",
        outfits=outfits,
        wardrobe_size=len(items),
    )


# ── Wardrobe Gap Analysis ───────────────────────────────────────────


CAPSULE_FORMULA = {
    "winter": {"верх": 5, "низ": 3, "верхняя одежда": 2, "обувь": 2, "аксессуары": 2},
    "spring": {"верх": 5, "низ": 3, "верхняя одежда": 1, "обувь": 2, "аксессуары": 2},
    "summer": {"верх": 6, "низ": 3, "обувь": 2, "аксессуары": 1, "сумки": 1},
    "autumn": {"верх": 5, "низ": 3, "верхняя одежда": 2, "обувь": 2, "аксессуары": 2},
    "all": {"верх": 5, "низ": 3, "верхняя одежда": 1, "обувь": 2, "аксессуары": 1},
}


class GapItem(BaseModel):
    category: str
    need: int
    have: int
    deficit: int
    suggestion: str
    products: list[dict] = Field(default_factory=list)


class GapsResponse(BaseModel):
    status: str
    season: str
    wardrobe_size: int
    completeness: float
    gaps: list[GapItem]


@router.get("/wardrobe/gaps", response_model=GapsResponse)
async def wardrobe_gaps(
    season: str = Query("all", description="Target season"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyze wardrobe gaps and suggest products to fill them."""
    result = await db.execute(
        select(WardrobeItem)
        .where(WardrobeItem.user_id == current_user.id)
    )
    items = list(result.scalars().all())

    category_counts: Counter[str] = Counter()
    for item in items:
        cat = (item.category or "другое").strip().lower()
        category_counts[cat] += 1

    formula = CAPSULE_FORMULA.get(season.lower(), CAPSULE_FORMULA["all"])
    total_need = sum(formula.values())
    total_have = sum(min(category_counts.get(cat, 0), need) for cat, need in formula.items())
    completeness = total_have / total_need if total_need > 0 else 0.0

    suggestion_map = {
        "верх": "Базовая футболка, рубашка или свитер",
        "низ": "Прямые джинсы или классические брюки",
        "верхняя одежда": "Лёгкая куртка или пальто по сезону",
        "обувь": "Универсальные кроссовки или ботинки",
        "аксессуары": "Ремень, шарф или часы для завершения образа",
        "сумки": "Базовая сумка нейтрального цвета",
    }

    gaps: list[GapItem] = []
    for cat, need in formula.items():
        have = category_counts.get(cat, 0)
        deficit = max(need - have, 0)
        if deficit <= 0:
            continue

        products_data: list[dict] = []
        try:
            search_terms = {
                "верх": ["футболка", "рубашка", "свитер"],
                "низ": ["джинсы", "брюки"],
                "верхняя одежда": ["куртка", "пальто"],
                "обувь": ["кроссовки", "ботинки"],
                "аксессуары": ["ремень", "шарф"],
                "сумки": ["сумка"],
            }
            terms = search_terms.get(cat, [cat])[:2]
            gender = "unisex"
            if current_user.profile and current_user.profile.gender:
                gender = current_user.profile.gender

            conditions = [MarketplaceProduct.name.ilike(f"%{t}%") for t in terms]
            stmt = (
                select(MarketplaceProduct)
                .where(
                    or_(*conditions),
                    MarketplaceProduct.image_url.isnot(None),
                    MarketplaceProduct.image_url != "",
                )
            )
            if gender != "unisex":
                stmt = stmt.where(
                    or_(
                        MarketplaceProduct.gender == gender,
                        MarketplaceProduct.gender == "unisex",
                        MarketplaceProduct.gender.is_(None),
                    )
                )
            stmt = stmt.order_by(
                MarketplaceProduct.rating.desc().nullslast()
            ).limit(3)

            prods = list((await db.execute(stmt)).scalars().all())
            products_data = [
                {
                    "id": str(p.id),
                    "name": p.name,
                    "brand": p.brand,
                    "price": p.price,
                    "original_price": p.original_price,
                    "image_url": p.image_url,
                    "deep_link": append_affiliate(p.deep_link, p.marketplace),
                    "marketplace": p.marketplace,
                }
                for p in prods
            ]
        except Exception:
            pass

        gaps.append(GapItem(
            category=cat,
            need=need,
            have=have,
            deficit=deficit,
            suggestion=suggestion_map.get(cat, f"Добавьте {cat}"),
            products=products_data,
        ))

    gaps.sort(key=lambda g: g.deficit, reverse=True)

    return GapsResponse(
        status="ok",
        season=season,
        wardrobe_size=len(items),
        completeness=round(completeness, 2),
        gaps=gaps,
    )


# ------------------------------------------------------------------
# Outfit Calendar
# ------------------------------------------------------------------

class PlannedOutfitResponse(BaseModel):
    id: uuid.UUID
    plan_date: str
    outfit_id: uuid.UUID | None = None
    outfit_image_url: str | None = None
    outfit_style: str | None = None
    note: str | None = None
    occasion: str | None = None


@router.get("/calendar", response_model=list[PlannedOutfitResponse])
async def get_calendar(
    start: str = Query(..., description="Start date YYYY-MM-DD"),
    end: str = Query(..., description="End date YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from datetime import date as dt_date
    from shared.models.outfit import Outfit

    start_date = dt_date.fromisoformat(start)
    end_date = dt_date.fromisoformat(end)

    rows = (
        await db.execute(
            select(PlannedOutfit)
            .where(
                PlannedOutfit.user_id == current_user.id,
                PlannedOutfit.plan_date >= start_date,
                PlannedOutfit.plan_date <= end_date,
            )
            .order_by(PlannedOutfit.plan_date)
        )
    ).scalars().all()

    outfit_ids = [r.outfit_id for r in rows if r.outfit_id]
    outfit_map: dict[uuid.UUID, Outfit] = {}
    if outfit_ids:
        outfits = (
            await db.execute(select(Outfit).where(Outfit.id.in_(outfit_ids)))
        ).scalars().all()
        outfit_map = {o.id: o for o in outfits}

    result = []
    for r in rows:
        outfit = outfit_map.get(r.outfit_id) if r.outfit_id else None
        result.append(PlannedOutfitResponse(
            id=r.id,
            plan_date=r.plan_date.isoformat(),
            outfit_id=r.outfit_id,
            outfit_image_url=outfit.image_url if outfit else None,
            outfit_style=outfit.style if outfit else None,
            note=r.note,
            occasion=r.occasion,
        ))
    return result


class PlanOutfitRequest(BaseModel):
    plan_date: str
    outfit_id: uuid.UUID | None = None
    note: str | None = None
    occasion: str | None = None


@router.put("/calendar/{date_str}")
async def set_calendar_entry(
    date_str: str,
    body: PlanOutfitRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from datetime import date as dt_date

    plan_date = dt_date.fromisoformat(date_str)

    existing = (
        await db.execute(
            select(PlannedOutfit).where(
                PlannedOutfit.user_id == current_user.id,
                PlannedOutfit.plan_date == plan_date,
            )
        )
    ).scalar_one_or_none()

    if existing:
        existing.outfit_id = body.outfit_id
        existing.note = body.note
        existing.occasion = body.occasion
    else:
        entry = PlannedOutfit(
            user_id=current_user.id,
            plan_date=plan_date,
            outfit_id=body.outfit_id,
            note=body.note,
            occasion=body.occasion,
        )
        db.add(entry)

    await db.commit()
    return {"status": "ok", "date": date_str}


@router.delete("/calendar/{date_str}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_calendar_entry(
    date_str: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from datetime import date as dt_date

    plan_date = dt_date.fromisoformat(date_str)
    result = await db.execute(
        select(PlannedOutfit).where(
            PlannedOutfit.user_id == current_user.id,
            PlannedOutfit.plan_date == plan_date,
        )
    )
    entry = result.scalar_one_or_none()
    if entry:
        await db.delete(entry)
        await db.commit()
