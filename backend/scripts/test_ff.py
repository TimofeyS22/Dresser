"""Test FinnFlare catalog URLs."""
import asyncio
from playwright.async_api import async_playwright


async def test():
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
    )
    ctx = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        locale="ru-RU",
    )
    page = await ctx.new_page()

    urls = [
        "https://www.finn-flare.ru/catalog/zhenskaya-odezhda/zhenskie-puhoviki/",
        "https://www.finn-flare.ru/catalog/zhenskaya-odezhda/",
        "https://www.finn-flare.ru/zhenskaya-odezhda/zhenskie-puhoviki/",
        "https://www.finn-flare.ru/catalog/zhenskie-puhoviki/",
    ]
    for url in urls:
        try:
            r = await page.goto(url, wait_until="domcontentloaded", timeout=15000)
            await page.wait_for_timeout(3000)
            t = await page.title()
            cards = await page.evaluate("() => document.querySelectorAll('.product-element').length")
            print(f"  {url}")
            print(f"    status={r.status} title={t[:40]} cards={cards}")
        except Exception as e:
            print(f"  {url}")
            print(f"    ERROR: {str(e)[:80]}")

    await browser.close()
    await pw.stop()


asyncio.run(test())
