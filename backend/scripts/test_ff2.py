"""Test FinnFlare exact selectors used in scraper."""
import asyncio
from playwright.async_api import async_playwright

async def main():
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(headless=True)
    page = await browser.new_page()
    
    url = "https://www.finn-flare.ru/catalog/zhenskie-puhoviki/"
    resp = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
    await page.wait_for_timeout(5000)
    
    data = await page.evaluate("""() => {
        const all = document.querySelectorAll('.product-element');
        const withSku = document.querySelectorAll('.product-element[data-sku]');
        
        let sample = null;
        if (withSku.length > 0) {
            const card = withSku[0];
            const sku = card.dataset.sku;
            const link = card.querySelector('a[href]');
            const img = card.querySelector('img[src*="cdn.finnflare"], img[src*="finn-flare"]');
            const allImgs = Array.from(card.querySelectorAll('img')).map(i => ({src: i.src, cls: i.className}));
            const priceEls = card.querySelectorAll('[class*="price"]');
            const prices = Array.from(priceEls).map(p => ({cls: p.className, text: p.textContent.trim()}));
            const nameEl = card.querySelector('.catalog-item-name, .item-name, .product-name');
            
            sample = {
                sku,
                href: link ? link.href : 'NO LINK',
                img: img ? img.src : 'NO IMG',
                allImgs,
                prices,
                nameEl: nameEl ? nameEl.textContent.trim() : 'NO NAME EL',
                outerHTMLSnippet: card.outerHTML.substring(0, 1500),
            };
        }
        
        return {
            allCount: all.length,
            withSkuCount: withSku.length,
            sample
        };
    }""")
    
    print(f"  .product-element: {data['allCount']}")
    print(f"  .product-element[data-sku]: {data['withSkuCount']}")
    if data['sample']:
        s = data['sample']
        print(f"  Sample SKU: {s['sku']}")
        print(f"  Sample href: {s['href']}")
        print(f"  Sample img: {s['img']}")
        print(f"  Sample imgs: {len(s['allImgs'])}")
        for im in s['allImgs'][:3]:
            print(f"    {im['cls']}: {im['src'][:100]}")
        print(f"  Prices: {s['prices']}")
        print(f"  Name el: {s['nameEl']}")
        print(f"  HTML snippet:\n{s['outerHTMLSnippet'][:800]}")
    
    await page.close()
    await browser.close()
    await pw.stop()

asyncio.run(main())
