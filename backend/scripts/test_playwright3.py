"""Test with domcontentloaded + scroll + wait."""
import asyncio
from playwright.async_api import async_playwright


async def test():
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
    )

    brands = [
        ("https://respect-shoes.ru/dlya_zhenshchin/obuv/", "Respect"),
        ("https://www.charuel.ru/catalogue/odezhda/platya/", "Charuel"),
        ("https://lichi.com/ru/ru", "LICHI"),
        ("https://www.finn-flare.ru/catalog/zhenskaya-odezhda/", "FinnFlare"),
        ("https://12storeez.com/catalog/dresses/womencollection", "12Storeez"),
        ("https://monochrome.ru/", "Monochrome"),
        ("https://gloria-jeans.ru/category/zhenskaya-odezhda/platya", "GloriaJeans"),
    ]

    for url, name in brands:
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            locale="ru-RU",
            viewport={"width": 1280, "height": 800},
        )
        page = await ctx.new_page()
        await page.route("**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf,eot}", lambda r: r.abort())

        try:
            resp = await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            await page.wait_for_timeout(5000)
            # Scroll down to trigger lazy loading
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)

            data = await page.evaluate("""() => {
                const classPatterns = {};
                for (const el of document.querySelectorAll('[class]')) {
                    for (const cls of el.classList) {
                        if (/product|card|item|goods|catalog/i.test(cls) && el.querySelector('img')) {
                            classPatterns[cls] = (classPatterns[cls] || 0) + 1;
                        }
                    }
                }
                const sorted = Object.entries(classPatterns).sort((a, b) => b[1] - a[1]).slice(0, 10);

                // Try to find product cards with images + text
                let bestSelector = '';
                let bestCount = 0;
                for (const [cls, count] of sorted) {
                    if (count >= 3) {
                        bestSelector = '.' + cls;
                        bestCount = count;
                        break;
                    }
                }

                let sample = null;
                if (bestSelector) {
                    const el = document.querySelector(bestSelector);
                    if (el) {
                        const imgs = Array.from(el.querySelectorAll('img')).map(i => i.src || i.dataset.src || '').filter(Boolean);
                        const links = Array.from(el.querySelectorAll('a[href]')).map(a => a.href);
                        sample = {
                            text: el.textContent.trim().substring(0, 200),
                            imgs: imgs.slice(0, 2),
                            links: links.slice(0, 2),
                            html: el.outerHTML.substring(0, 300),
                        };
                    }
                }

                return {
                    patterns: sorted,
                    bestSelector,
                    bestCount,
                    sample,
                    bodyLen: document.body?.innerHTML?.length || 0,
                };
            }""")

            print(f"\n=== {name} === status={resp.status} bodyLen={data['bodyLen']}")
            print(f"  patterns: {data['patterns'][:6]}")
            print(f"  best: {data['bestSelector']} count={data['bestCount']}")
            if data.get("sample"):
                s = data["sample"]
                print(f"  sample text: {s['text'][:100]}")
                print(f"  sample imgs: {s['imgs'][:1]}")
                print(f"  sample links: {s['links'][:1]}")

        except Exception as e:
            print(f"\n=== {name} === ERROR: {str(e)[:100]}")
        finally:
            await ctx.close()

    await browser.close()
    await pw.stop()


asyncio.run(test())
