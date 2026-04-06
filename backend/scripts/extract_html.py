"""Get raw HTML of product cards for FinnFlare and Charuel."""
import asyncio
from playwright.async_api import async_playwright


async def test():
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
    )

    async def get_card_html(url, name, selector, wait_ms=5000):
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            locale="ru-RU",
            viewport={"width": 1280, "height": 800},
        )
        page = await ctx.new_page()
        await page.route("**/*.{woff,woff2,ttf,eot}", lambda r: r.abort())
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            await page.wait_for_timeout(wait_ms)
            html = await page.evaluate(
                f"""() => {{
                const els = document.querySelectorAll('{selector}');
                return Array.from(els).slice(0, 2).map(e => e.outerHTML.substring(0, 2000));
            }}"""
            )
            print(f"\n=== {name} ===")
            for i, h in enumerate(html):
                print(f"--- card {i} ---")
                print(h[:1500])
        except Exception as e:
            print(f"\n=== {name} === ERROR: {str(e)[:120]}")
        finally:
            await ctx.close()

    await get_card_html(
        "https://www.finn-flare.ru/catalog/zhenskaya-odezhda/",
        "FinnFlare",
        ".product-element",
    )
    await get_card_html(
        "https://www.charuel.ru/catalogue/odezhda/platya/",
        "Charuel",
        ".card__view",
    )
    await get_card_html(
        "https://respect-shoes.ru/dlya_zhenshchin/obuv/",
        "Respect",
        ".cards__item",
    )

    # Try LICHI again with more wait time
    ctx = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        locale="ru-RU",
        viewport={"width": 1280, "height": 800},
    )
    page = await ctx.new_page()
    try:
        xhr_urls = []
        page.on("response", lambda r: xhr_urls.append(f"{r.status} {r.url[:100]}") if "api" in r.url.lower() or "product" in r.url.lower() else None)
        await page.goto("https://lichi.com/ru/ru/catalog/dresses", wait_until="domcontentloaded", timeout=25000)
        await page.wait_for_timeout(10000)
        print(f"\n=== LICHI === XHR calls with api/product:")
        for u in xhr_urls:
            print(f"  {u}")
        html_len = await page.evaluate("() => document.body.innerHTML.length")
        links = await page.evaluate("""() => Array.from(document.querySelectorAll('a[href*="/product/"]')).map(a => a.href).slice(0, 5)""")
        print(f"  bodyLen={html_len} product links={links}")
    except Exception as e:
        print(f"\n=== LICHI === ERROR: {str(e)[:120]}")
    finally:
        await ctx.close()

    await browser.close()
    await pw.stop()


asyncio.run(test())
