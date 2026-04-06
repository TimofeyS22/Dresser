"""
Seed script — populates the database with sample data for development and testing.

Usage:
    python -m scripts.seed_data          (from backend/)
    python scripts/seed_data.py          (from backend/)
"""

import asyncio
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from shared.config.settings import settings
from shared.models.database import Base, async_session_factory, engine
from shared.models.outfit import Outfit, OutfitItem
from shared.models.product import MarketplaceProduct
from shared.models.subscription import Subscription, SubscriptionPlan
from shared.models.user import User, UserProfile

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def seed_users(session: AsyncSession) -> list[User]:
    users = [
        User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
            email="demo@dresser.app",
            password_hash=pwd_context.hash("DemoPass123!"),
            name="Demo User",
            subscription_plan="premium",
        ),
        User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000002"),
            email="test@dresser.app",
            password_hash=pwd_context.hash("TestPass123!"),
            name="Test User",
            subscription_plan="free",
        ),
    ]
    for u in users:
        session.add(u)
    await session.flush()

    profiles = [
        UserProfile(
            user_id=users[0].id,
            gender="female",
            age=27,
            height=168,
            weight=58,
            body_type="hourglass",
            style_preferences=["casual", "minimalist", "romantic"],
            budget_level="high",
            city="Москва",
            marketplaces=["wildberries", "lamoda"],
        ),
        UserProfile(
            user_id=users[1].id,
            gender="male",
            age=32,
            height=182,
            weight=80,
            body_type="athletic",
            style_preferences=["streetwear", "smart-casual"],
            budget_level="medium",
            city="Санкт-Петербург",
            marketplaces=["ozon", "wildberries"],
        ),
    ]
    for p in profiles:
        session.add(p)
    await session.flush()
    print(f"  Created {len(users)} users with profiles")
    return users


async def seed_outfits(session: AsyncSession) -> list[Outfit]:
    outfits_data = [
        {
            "style": "casual",
            "season": "summer",
            "gender": "female",
            "description": "Лёгкий летний образ: льняные брюки, белый топ и соломенная сумка.",
            "colors": ["white", "beige", "natural"],
            "items": [
                {"category": "top", "name": "Белый льняной топ"},
                {"category": "bottom", "name": "Льняные брюки бежевые"},
                {"category": "shoes", "name": "Плетёные сандалии"},
                {"category": "accessory", "name": "Соломенная сумка"},
            ],
        },
        {
            "style": "formal",
            "season": "winter",
            "gender": "male",
            "description": "Деловой зимний образ: шерстяное пальто, костюм-тройка, кожаные ботинки.",
            "colors": ["navy", "charcoal", "brown"],
            "items": [
                {"category": "outerwear", "name": "Шерстяное пальто тёмно-синее"},
                {"category": "top", "name": "Белая рубашка slim-fit"},
                {"category": "bottom", "name": "Брюки классические угольные"},
                {"category": "shoes", "name": "Кожаные челси коричневые"},
            ],
        },
        {
            "style": "streetwear",
            "season": "autumn",
            "gender": "unisex",
            "description": "Осенний стритвир: оверсайз худи, карго-штаны и кроссовки.",
            "colors": ["olive", "black", "white"],
            "items": [
                {"category": "top", "name": "Оверсайз худи оливковое"},
                {"category": "bottom", "name": "Карго-штаны чёрные"},
                {"category": "shoes", "name": "Nike Air Force 1"},
                {"category": "accessory", "name": "Кепка чёрная"},
            ],
        },
        {
            "style": "minimalist",
            "season": "spring",
            "gender": "female",
            "description": "Минималистичный весенний образ: тренч, прямые джинсы, лоферы.",
            "colors": ["camel", "denim", "black"],
            "items": [
                {"category": "outerwear", "name": "Тренч бежевый классический"},
                {"category": "top", "name": "Чёрная водолазка"},
                {"category": "bottom", "name": "Прямые джинсы"},
                {"category": "shoes", "name": "Чёрные кожаные лоферы"},
            ],
        },
        {
            "style": "smart-casual",
            "season": "summer",
            "gender": "male",
            "description": "Смарт-кэжуал для лета: поло, чиносы, мокасины.",
            "colors": ["light-blue", "khaki", "tan"],
            "items": [
                {"category": "top", "name": "Поло голубое"},
                {"category": "bottom", "name": "Чиносы бежевые"},
                {"category": "shoes", "name": "Замшевые мокасины"},
            ],
        },
    ]

    outfits = []
    for i, data in enumerate(outfits_data):
        outfit = Outfit(
            id=uuid.uuid4(),
            image_url=f"https://cdn.dresser.app/seed/outfit_{i + 1}.jpg",
            style=data["style"],
            season=data["season"],
            gender=data["gender"],
            description=data["description"],
            colors=data["colors"],
        )
        session.add(outfit)
        await session.flush()

        for item_data in data["items"]:
            item = OutfitItem(
                id=uuid.uuid4(),
                outfit_id=outfit.id,
                category=item_data["category"],
                name=item_data["name"],
            )
            session.add(item)

        outfits.append(outfit)

    await session.flush()
    print(f"  Created {len(outfits)} outfits with items")
    return outfits


async def seed_products(session: AsyncSession) -> list[MarketplaceProduct]:
    products_data = [
        {
            "marketplace": "wildberries",
            "external_id": "wb-100001",
            "name": "Кроссовки Nike Air Force 1 '07",
            "image_url": "https://cdn.dresser.app/seed/product_af1.jpg",
            "price": 11990.0,
            "original_price": 14990.0,
            "rating": 4.8,
            "review_count": 5421,
            "brand": "Nike",
            "deep_link": "https://www.wildberries.ru/catalog/100001",
        },
        {
            "marketplace": "lamoda",
            "external_id": "lm-200002",
            "name": "Тренч бежевый Mango",
            "image_url": "https://cdn.dresser.app/seed/product_trench.jpg",
            "price": 8990.0,
            "original_price": 12990.0,
            "rating": 4.6,
            "review_count": 312,
            "brand": "Mango",
            "deep_link": "https://www.lamoda.ru/p/200002",
        },
        {
            "marketplace": "ozon",
            "external_id": "oz-300003",
            "name": "Худи оверсайз хлопок",
            "image_url": "https://cdn.dresser.app/seed/product_hoodie.jpg",
            "price": 3490.0,
            "rating": 4.4,
            "review_count": 890,
            "brand": "HARD",
            "deep_link": "https://www.ozon.ru/product/300003",
        },
        {
            "marketplace": "wildberries",
            "external_id": "wb-400004",
            "name": "Джинсы прямые Levi's 501",
            "image_url": "https://cdn.dresser.app/seed/product_jeans.jpg",
            "price": 7990.0,
            "original_price": 9990.0,
            "rating": 4.7,
            "review_count": 2103,
            "brand": "Levi's",
            "deep_link": "https://www.wildberries.ru/catalog/400004",
        },
        {
            "marketplace": "lamoda",
            "external_id": "lm-500005",
            "name": "Лоферы кожаные чёрные Ecco",
            "image_url": "https://cdn.dresser.app/seed/product_loafers.jpg",
            "price": 13990.0,
            "rating": 4.9,
            "review_count": 178,
            "brand": "Ecco",
            "deep_link": "https://www.lamoda.ru/p/500005",
        },
    ]

    products = []
    for data in products_data:
        product = MarketplaceProduct(
            id=uuid.uuid4(),
            marketplace=data["marketplace"],
            external_id=data["external_id"],
            name=data["name"],
            image_url=data["image_url"],
            price=data["price"],
            original_price=data.get("original_price"),
            rating=data.get("rating"),
            review_count=data.get("review_count"),
            brand=data.get("brand"),
            deep_link=data.get("deep_link"),
            in_stock=True,
        )
        session.add(product)
        products.append(product)

    await session.flush()
    print(f"  Created {len(products)} marketplace products")
    return products


async def seed_subscriptions(session: AsyncSession, users: list[User]):
    sub = Subscription(
        id=uuid.uuid4(),
        user_id=users[0].id,
        plan=SubscriptionPlan.PREMIUM,
        is_active=True,
    )
    session.add(sub)
    await session.flush()
    print("  Created 1 premium subscription")


async def main():
    print("Dresser — Seeding database...")
    print(f"  Database: {settings.DATABASE_URL}")
    print()

    await create_tables()

    async with async_session_factory() as session:
        try:
            users = await seed_users(session)
            await seed_outfits(session)
            await seed_products(session)
            await seed_subscriptions(session, users)
            await session.commit()
            print()
            print("Seed complete!")
            print()
            print("Test accounts:")
            print("  demo@dresser.app / DemoPass123!  (premium)")
            print("  test@dresser.app / TestPass123!  (free)")
        except Exception as exc:
            await session.rollback()
            print(f"Seed failed: {exc}")
            raise


if __name__ == "__main__":
    asyncio.run(main())
