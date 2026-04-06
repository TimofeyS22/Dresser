"""Extract detailed product data samples from working brands."""
import asyncio
import json
from playwright.async_api import async_playwright


async def test():
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
    )

    async def extract_brand(url, name, extract_js, wait_ms=5000):
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            locale="ru-RU",
            viewport={"width": 1280, "height": 800},
        )
        page = await ctx.new_page()
        await page.route("**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf,eot}", lambda r: r.abort())
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            await page.wait_for_timeout(wait_ms)
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)
            data = await page.evaluate(extract_js)
            print(f"\n=== {name} === url={url}")
            print(f"  count={data.get('count', 0)}")
            for p in data.get("products", [])[:3]:
                print(f"  {json.dumps(p, ensure_ascii=False)[:200]}")
        except Exception as e:
            print(f"\n=== {name} === ERROR: {str(e)[:120]}")
        finally:
            await ctx.close()

    # RESPECT
    await extract_brand(
        "https://respect-shoes.ru/dlya_zhenshchin/obuv/",
        "Respect",
        """() => {
            const cards = document.querySelectorAll('.cards__item .card');
            const products = Array.from(cards).slice(0, 5).map(c => {
                const link = c.querySelector('a[href]');
                const name = c.querySelector('.card__title, .card__name, [class*="name"]');
                const price = c.querySelector('.card__price, [class*="price"]');
                const img = c.querySelector('img[src], img[data-src]');
                return {
                    url: link?.href || '',
                    name: name?.textContent?.trim() || c.textContent?.trim()?.substring(0, 60) || '',
                    price: price?.textContent?.trim() || '',
                    img: img?.src || img?.dataset?.src || '',
                };
            });
            return {count: cards.length, products};
        }""",
    )

    # CHARUEL
    await extract_brand(
        "https://www.charuel.ru/catalogue/odezhda/platya/",
        "Charuel",
        """() => {
            const cards = document.querySelectorAll('.card__view, .catalog-section__item, .card');
            const products = Array.from(cards).slice(0, 5).map(c => {
                const link = c.querySelector('a[href]');
                const name = c.querySelector('[class*="name"], [class*="title"]');
                const price = c.querySelector('[class*="price"]');
                const img = c.querySelector('img[data-src], img[src]');
                const allImgs = Array.from(c.querySelectorAll('img')).map(i => ({src: i.src, dsrc: i.dataset?.src || '', lazy: i.loading}));
                return {
                    url: link?.href || '',
                    name: name?.textContent?.trim() || '',
                    price: price?.textContent?.trim() || '',
                    img: img?.dataset?.src || img?.src || '',
                    allImgs: allImgs.slice(0, 3),
                    classes: c.className,
                    html: c.outerHTML.substring(0, 300),
                };
            });
            return {count: cards.length, products};
        }""",
    )

    # FINN FLARE
    await extract_brand(
        "https://www.finn-flare.ru/catalog/zhenskaya-odezhda/",
        "FinnFlare",
        """() => {
            const cards = document.querySelectorAll('.product-element');
            const products = Array.from(cards).slice(0, 5).map(c => {
                const link = c.querySelector('a[href]');
                const name = c.querySelector('[class*="name"], [class*="title"], .item-name');
                const price = c.querySelector('[class*="price"]');
                const img = c.querySelector('img[src], img[data-src]');
                return {
                    url: link?.href || '',
                    name: name?.textContent?.trim() || c.querySelector('.item-preview + *')?.textContent?.trim()?.substring(0, 60) || '',
                    price: price?.textContent?.trim() || '',
                    img: img?.src || img?.dataset?.src || '',
                    classes: c.className.substring(0, 80),
                    html: c.outerHTML.substring(0, 400),
                };
            });
            return {count: cards.length, products};
        }""",
    )

    # MONOCHROME
    await extract_brand(
        "https://monochrome.ru/",
        "Monochrome",
        """() => {
            const cards = document.querySelectorAll('.catalog');
            const products = Array.from(cards).slice(0, 5).map(c => {
                const link = c.querySelector('a[href]');
                const name = c.querySelector('.catalog__name, [class*="name"]');
                const price = c.querySelector('.catalog__price, [class*="price"]');
                const img = c.querySelector('img[src]');
                return {
                    url: link?.href || '',
                    name: name?.textContent?.trim() || '',
                    price: price?.textContent?.trim() || '',
                    img: img?.src || '',
                };
            });
            return {count: cards.length, products};
        }""",
    )

    # LICHI - try catalog page
    await extract_brand(
        "https://lichi.com/ru/ru/catalog/dresses",
        "LICHI",
        """() => {
            // Check all elements
            const allEls = document.querySelectorAll('[class]');
            const patterns = {};
            for (const el of allEls) {
                for (const cls of el.classList) {
                    if (/product|card|item|catalog/i.test(cls)) {
                        patterns[cls] = (patterns[cls] || 0) + 1;
                    }
                }
            }
            const sorted = Object.entries(patterns).sort((a,b) => b[1]-a[1]).slice(0,10);

            // Try to find product links
            const links = Array.from(document.querySelectorAll('a[href*="/product/"]'));
            const products = links.slice(0, 5).map(a => {
                const parent = a.closest('[class]');
                return {
                    url: a.href,
                    text: a.textContent.trim().substring(0, 60),
                    parentClass: parent?.className?.substring(0, 80) || '',
                };
            });

            return {count: links.length, products, patterns: sorted};
        }""",
        wait_ms=8000,
    )

    await browser.close()
    await pw.stop()


asyncio.run(test())
