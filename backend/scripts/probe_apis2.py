"""Deep probe: check actual product data on catalog/product pages."""
import httpx
import asyncio
import re
import json


async def test():
    hdrs = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    }
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as c:
        # FINN FLARE catalog page — check for JSON-LD products
        r = await c.get("https://www.finn-flare.ru/catalog/zhenskaya-odezhda/platya/", headers=hdrs)
        lds = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', r.text, re.DOTALL)
        print(f"=== FINN FLARE catalog ===  status={r.status_code} ld_scripts={len(lds)}")
        for i, ld in enumerate(lds):
            try:
                d = json.loads(ld)
                t = d.get("@type", "?")
                print(f"  LD[{i}]: @type={t}", str(d)[:200])
            except:
                print(f"  LD[{i}]: parse error, len={len(ld)}")
        # Also check for product cards with prices in HTML
        prices = re.findall(r'data-price="(\d+)"', r.text[:100000])
        products = re.findall(r'data-product-id="([^"]+)"', r.text[:100000])
        print(f"  data-price count: {len(prices)}, data-product-id count: {len(products)}")
        names = re.findall(r'class="product[_-]?name[^"]*"[^>]*>([^<]+)', r.text[:100000])
        print(f"  product names: {names[:3]}")

        # FINN FLARE single product page
        r1 = await c.get("https://www.finn-flare.ru/catalog/zhenskaya-odezhda/platya/platye-zhensko-fwc110139-1220/", headers=hdrs)
        lds1 = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', r1.text, re.DOTALL)
        print(f"\n=== FINN FLARE product page === status={r1.status_code} ld={len(lds1)}")
        for i, ld in enumerate(lds1):
            try:
                d = json.loads(ld)
                t = d.get("@type", "?")
                print(f"  LD[{i}]: @type={t}", str(d)[:300])
            except:
                pass

        # Charuel — try a specific product page with full headers
        r2 = await c.get("https://www.charuel.ru/catalogue/odezhda/platya/platye/platye-zhenskoe-1022/", headers=hdrs)
        lds2 = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', r2.text, re.DOTALL)
        prices2 = re.findall(r'"price"[:\s]*["\']?(\d[\d.]*)', r2.text[:50000])
        print(f"\n=== CHARUEL product === status={r2.status_code} ld={len(lds2)} prices={prices2[:3]}")

        # Monochrome
        r3 = await c.get("https://monochrome.ru/catalog", headers=hdrs)
        lds3 = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', r3.text, re.DOTALL)
        products3 = re.findall(r'data-product[^"]*="([^"]+)"', r3.text[:100000])
        # Check for Next.js data
        nd3 = re.search(r'__NEXT_DATA__[^>]*>({.*?})</script>', r3.text[:500000], re.DOTALL)
        print(f"\n=== MONOCHROME === status={r3.status_code} ld={len(lds3)} products={len(products3)}")
        if nd3:
            try:
                data = json.loads(nd3.group(1))
                print(f"  __NEXT_DATA__ keys: {list(data.get('props',{}).get('pageProps',{}).keys())[:10]}")
                pp = data.get("props", {}).get("pageProps", {})
                if "products" in pp:
                    print(f"  products count: {len(pp['products'])}")
                    if pp["products"]:
                        print(f"  sample: {json.dumps(pp['products'][0], ensure_ascii=False)[:300]}")
            except:
                print(f"  __NEXT_DATA__ parse error")

        # Henderson - try with Referer
        r4 = await c.get("https://henderson.ru/catalog/rubashki/", headers={**hdrs, "Referer": "https://henderson.ru/"})
        nd4 = re.search(r'__NEXT_DATA__[^>]*>({.*?})</script>', r4.text[:500000], re.DOTALL)
        print(f"\n=== HENDERSON === status={r4.status_code} NEXT_DATA={'YES' if nd4 else 'NO'}")
        if nd4:
            try:
                data = json.loads(nd4.group(1))
                pp = data.get("props", {}).get("pageProps", {})
                print(f"  pageProps keys: {list(pp.keys())[:10]}")
            except:
                print("  parse error")


asyncio.run(test())
