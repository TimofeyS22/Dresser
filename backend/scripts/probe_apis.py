"""Probe brand APIs to find working endpoints."""
import httpx
import asyncio
import re
import json


async def test():
    hdrs = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "*/*",
    }
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as c:
        # Henderson
        r = await c.get("https://henderson.ru/catalog/rubashki/", headers=hdrs)
        nd = re.search(r"__NEXT_DATA__.*?({.*?})</script>", r.text[:200000], re.DOTALL)
        print(f"Henderson: status={r.status_code} NEXT_DATA={'YES len='+str(len(nd.group(1))) if nd else 'NO'}")
        apis = set(re.findall(r'["\'](/api/[^"\']+)["\']', r.text[:100000]))
        print(f"  apis: {list(apis)[:10]}")

        # Respect
        r2 = await c.get("https://respect-shoes.ru/dlya_zhenshchin/obuv/", headers=hdrs)
        apis2 = set(re.findall(r'["\']([^"\']*(?:api|ajax|json)[^"\']*)["\']', r2.text[:80000]))
        print(f"Respect: status={r2.status_code} apis: {list(apis2)[:10]}")

        # Charuel
        r3 = await c.get("https://www.charuel.ru/catalogue/odezhda/", headers=hdrs)
        apis3 = set(re.findall(r'["\']([^"\']*(?:ajax|json|bitrix)[^"\']*)["\']', r3.text[:80000]))
        print(f"Charuel: status={r3.status_code} apis: {list(apis3)[:10]}")

        # LICHI - find shop identifier
        r4 = await c.get("https://lichi.com/ru/ru/catalog/dresses", headers=hdrs)
        shops = re.findall(r'shop[_id]*["\s:=]+["\']?([a-zA-Z0-9_-]+)', r4.text[:200000])
        lichi_apis = re.findall(r'(api\.lichi\.com/[^"\'\\s]+)', r4.text[:200000])
        print(f"LICHI: status={r4.status_code} shops={list(set(shops))[:10]} apis={list(set(lichi_apis))[:5]}")

        # Gloria Jeans - try with cookies from main page
        r5 = await c.get("https://www.gloria-jeans.ru/", headers=hdrs)
        cookies = dict(r5.cookies)
        print(f"GJ: status={r5.status_code} cookies={list(cookies.keys())[:5]}")
        apis5 = set(re.findall(r'["\']([^"\']*(?:api|catalog\.json|product)[^"\']*)["\']', r5.text[:80000]))
        print(f"  apis: {list(apis5)[:10]}")

        # 12storeez
        r6 = await c.get("https://12storeez.com/", headers=hdrs)
        apis6 = set(re.findall(r'["\']([^"\']*(?:api|graphql|json)[^"\']*)["\']', r6.text[:80000]))
        print(f"12storeez: status={r6.status_code} apis: {list(apis6)[:10]}")

        # Ekonika
        r7 = await c.get("https://ekonika.ru/catalog/shoes", headers=hdrs)
        apis7 = set(re.findall(r'["\']([^"\']*(?:api|ajax|json|graphql)[^"\']*)["\']', r7.text[:80000]))
        print(f"Ekonika: status={r7.status_code} apis: {list(apis7)[:10]}")

        # FINN FLARE
        r8 = await c.get("https://www.finn-flare.ru/catalog/zhenskaya-odezhda/", headers=hdrs)
        apis8 = set(re.findall(r'["\']([^"\']*(?:api|ajax|json|bitrix)[^"\']*)["\']', r8.text[:80000]))
        print(f"FINN FLARE: status={r8.status_code} apis: {list(apis8)[:10]}")

        # Monochrome
        r9 = await c.get("https://monochrome.ru/", headers=hdrs)
        apis9 = set(re.findall(r'["\']([^"\']*(?:api|ajax|json|graphql)[^"\']*)["\']', r9.text[:80000]))
        print(f"Monochrome: status={r9.status_code} apis: {list(apis9)[:10]}")


asyncio.run(test())
