import uuid

from services.scraper_service.ingestion_profiles import infer_category_from_name, normalize_brand
from services.scraper_service.product_quality import assess_product_quality
from services.scraper_service.scraper_manager import ScraperManager
from services.scraper_service.taxonomy import infer_taxonomy
from shared.models.product import MarketplaceProduct


def test_normalize_brand_aliases():
    assert normalize_brand("H & M") == "hm"
    assert normalize_brand("  Pull and Bear ") == "pull&bear"
    assert normalize_brand("ЗАРА") == "zara"


def test_infer_category_from_name():
    assert infer_category_from_name("Женская футболка oversize") == "tshirt"
    assert infer_category_from_name("Классическое пальто женское") == "coat"
    assert infer_category_from_name("Unknown product name") == ""


def test_assess_product_quality_penalizes_duplicates():
    payload = {
        "name": "Платье Mango midi",
        "image_url": "https://cdn.example.com/image.jpg",
        "images": ["https://cdn.example.com/image.jpg"],
        "deep_link": "https://example.com/product",
        "price": 4990.0,
        "brand": "Mango",
    }
    score_without_duplicates, issues_without = assess_product_quality(payload)
    score_with_duplicates, issues_with = assess_product_quality(
        {**payload, "duplicate_candidates": 2}
    )

    assert score_without_duplicates > score_with_duplicates
    assert "duplicate_candidates_detected" not in issues_without
    assert "duplicate_candidates_detected" in issues_with


def test_deduplicate_products_fuzzy_alias_match_and_ranking():
    first = MarketplaceProduct(
        id=uuid.uuid4(),
        marketplace="wildberries",
        external_id="wb-dedupe-1",
        name="Футболка оверсайз хлопок базовая",
        image_url="https://cdn.example.com/a.jpg",
        price=2999.0,
        rating=4.2,
        review_count=10,
        brand="H&M",
        deep_link="https://example.com/a",
        in_stock=True,
    )
    second = MarketplaceProduct(
        id=uuid.uuid4(),
        marketplace="ozon",
        external_id="oz-dedupe-2",
        name="Футболка оверсайз хлопковая базовая",
        image_url="https://cdn.example.com/b.jpg",
        price=2499.0,
        rating=4.8,
        review_count=120,
        brand="H & M",
        deep_link="https://example.com/b",
        in_stock=True,
    )

    assert ScraperManager._are_products_duplicates(first, second) is True
    assert ScraperManager._is_product_better(second, first) is True


def test_infer_taxonomy_from_category_key():
    category, gender, season = infer_taxonomy("women_dress", "Платье летнее миди")
    assert category == "dress"
    assert gender == "female"
    assert season == "summer"


def test_infer_taxonomy_fallback_from_name():
    category, gender, season = infer_taxonomy("", "Мужская зимняя куртка утепленная")
    assert category == "jacket"
    assert gender == "male"
    assert season == "winter"
