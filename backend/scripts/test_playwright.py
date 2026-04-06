"""Test Playwright on all brand catalog pages."""
import asyncio
from playwright.async_api import async_playwright


async def test():
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
    )
    ctx = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        locale="ru-RU",
    )
    page = await ctx.new_page()
    await page.route(
        "**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf,eot}",
        lambda r: r.abort(),
    )

    brands = [
        ("https://henderson.ru/catalog/rubashki/", "Henderson"),
        ("https://respect-shoes.ru/dlya_zhenshchin/obuv/", "Respect"),
        ("https://www.charuel.ru/catalogue/odezhda/platya/", "Charuel"),
        ("https://lichi.com/ru/ru/catalog/dresses", "LICHI"),
        ("https://monochrome.ru/catalog", "Monochrome"),
        ("https://www.finn-flare.ru/catalog/zhenskaya-odezhda/platya/", "FinnFlare"),
        ("https://ekonika.ru/catalog/shoes", "Ekonika"),
        ("https://12storeez.com/catalog/dresses/womencollection", "12Storeez"),
    ]

    for url, name in brands:
        try:
            resp = await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            await page.wait_for_timeout(3000)
            title = await page.title()
            products = await page.evaluate(
                """() => {
                const selectors = [
                    '[class*="product-card"]', '[class*="ProductCard"]',
                    '[class*="product-item"]', '[class*="catalog-item"]',
                    '[class*="goods-item"]', '[data-product-id]',
                    '[class*="CatalogProduct"]', '[class*="product_item"]',
                    '[class*="product__card"]', 'article[class*="product"]',
                    '.product-card', '.catalog-product',
                    '[class*="card-product"]', '[class*="card_product"]',
                    '[class*="item-card"]', '[itemtype*="Product"]',
                ];
                for (const sel of selectors) {
                    const els = document.querySelectorAll(sel);
                    if (els.length > 0) return {selector: sel, count: els.length};
                }
                return {selector: 'none', count: 0};
            }"""
            )
            print(
                f"{name:12s} status={resp.status} "
                f"title={title[:40]:40s} "
                f"products={products}"
            )
        except Exception as e:
            print(f"{name:12s} ERROR: {str(e)[:80]}")

    await browser.close()
    await pw.stop()


asyncio.run(test())
