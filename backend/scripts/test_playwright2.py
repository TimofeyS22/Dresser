"""Deep probe: find product selectors and extract sample data."""
import asyncio
import json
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
        viewport={"width": 1280, "height": 800},
    )
    page = await ctx.new_page()
    await page.route(
        "**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf,eot}",
        lambda r: r.abort(),
    )

    # Brand catalog URLs to test (fixed)
    brands = [
        ("https://respect-shoes.ru/dlya_zhenshchin/obuv/", "Respect", 5000),
        ("https://www.charuel.ru/catalogue/odezhda/platya/", "Charuel", 3000),
        ("https://lichi.com/ru/ru", "LICHI", 5000),
        ("https://monochrome.ru/", "Monochrome", 5000),
        ("https://www.finn-flare.ru/catalog/zhenskaya-odezhda/", "FinnFlare", 3000),
        ("https://12storeez.com/catalog/dresses/womencollection", "12Storeez", 5000),
    ]

    for url, name, wait_ms in brands:
        try:
            resp = await page.goto(url, wait_until="networkidle", timeout=25000)
            await page.wait_for_timeout(wait_ms)

            data = await page.evaluate(
                """() => {
                // Find all elements with links containing price-like text nearby
                const links = Array.from(document.querySelectorAll('a[href]'));
                const productLinks = [];
                for (const a of links) {
                    const href = a.getAttribute('href') || '';
                    const text = a.textContent || '';
                    const parent = a.closest('[class]');
                    const parentClass = parent ? parent.className : '';
                    // Check if link contains price-like text
                    if (/\\d{3,}\\s*(₽|руб|RUB)/i.test(text) || /\\d{3,}\\s*(₽|руб|RUB)/i.test(parent?.textContent || '')) {
                        productLinks.push({
                            href: href.substring(0, 80),
                            text: text.trim().substring(0, 60),
                            parentClass: parentClass.substring(0, 80),
                        });
                    }
                }

                // Find all elements with itemtype=Product
                const microdata = document.querySelectorAll('[itemtype*="Product"]');
                const microdataItems = Array.from(microdata).slice(0, 3).map(el => ({
                    tag: el.tagName,
                    class: el.className.substring(0, 60),
                    html: el.innerHTML.substring(0, 200),
                }));

                // Try common class patterns
                const classPatterns = {};
                const allEls = document.querySelectorAll('[class]');
                for (const el of allEls) {
                    for (const cls of el.classList) {
                        if (/product|card|item|goods|catalog/i.test(cls)) {
                            classPatterns[cls] = (classPatterns[cls] || 0) + 1;
                        }
                    }
                }

                // Get top patterns
                const sorted = Object.entries(classPatterns)
                    .sort((a, b) => b[1] - a[1])
                    .slice(0, 15);

                return {
                    productLinks: productLinks.slice(0, 5),
                    microdata: microdataItems,
                    classPatterns: sorted,
                    totalLinks: links.length,
                    bodyLen: document.body?.innerHTML?.length || 0,
                };
            }"""
            )

            print(f"\n=== {name} === status={resp.status}")
            print(f"  bodyLen={data['bodyLen']} totalLinks={data['totalLinks']}")
            print(f"  classPatterns: {data['classPatterns'][:8]}")
            print(f"  microdata: {len(data['microdata'])} items")
            for md in data["microdata"]:
                print(f"    {md['tag']} class={md['class']}")
            print(f"  productLinks: {len(data['productLinks'])}")
            for pl in data["productLinks"][:3]:
                print(f"    href={pl['href']} parent={pl['parentClass'][:60]}")

        except Exception as e:
            print(f"\n=== {name} === ERROR: {str(e)[:120]}")

    await browser.close()
    await pw.stop()


asyncio.run(test())
