import asyncio, re
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
from playwright.async_api import async_playwright

PRICE_RX = re.compile(r"\$?\s*([0-9][0-9\.,]{2,})", re.I)

@dataclass
class PropertyCard:
    title: str
    address: str
    price_text: str
    url: str
    beds: Optional[str] = None
    baths: Optional[str] = None
    parking: Optional[str] = None
    suburb: Optional[str] = None

def parse_price_to_number(price_text: str) -> Optional[int]:
    if not price_text:
        return None
    txt = price_text.replace(" ", "").lower()
    m = PRICE_RX.search(txt)
    if not m:
        return None
    num = m.group(1).replace(",", "")
    try:
        val = float(num)
        if "k" in txt and val < 5000:
            val *= 1000
        return int(round(val))
    except:
        return None

async def fetch_page_listings(page, url: str) -> List[PropertyCard]:
    await page.goto(url, wait_until="domcontentloaded")
    await page.wait_for_timeout(800)

    cards = []
    listing_cards = await page.locator('[data-testid="listing-card-wrapper"]').all()
    for lc in listing_cards:
        try:
            link = await lc.locator('a[data-testid="listing-card-link"]').first.get_attribute("href")
            full_url = f"https://www.realestate.com.au{link}" if link and link.startswith("/") else (link or "")
            title = await lc.locator('[data-testid="listing-card-title"]').first.text_content()
            address = await lc.locator('[data-testid="listing-card-subtitle"]').first.text_content()
            price_text = await lc.locator('[data-testid="listing-card-price"]').first.text_content()
            beds = await lc.locator('[data-testid="property-features-text"]:has-text("bed")').first.text_content().catch(lambda _: None)
            baths = await lc.locator('[data-testid="property-features-text"]:has-text("bath")').first.text_content().catch(lambda _: None)
            parking = await lc.locator('[data-testid="property-features-text"]:has-text("car")').first.text_content().catch(lambda _: None)

            cards.append(PropertyCard(
                title=(title or "").strip(),
                address=(address or "").strip(),
                price_text=(price_text or "").strip(),
                url=full_url or "",
                beds=beds or None,
                baths=baths or None,
                parking=parking or None,
                suburb=((address or "").split(",")[0].strip() if address else None)
            ))
        except:
            continue
    return cards

async def find_properties_wa(min_price: int = 500_000, max_price: int = 700_000, max_pages: int = 5) -> List[Dict]:
    base = "https://www.realestate.com.au/buy/between-{}-{}-in-wa/list-{}"
    results: List[PropertyCard] = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for page_num in range(1, max_pages + 1):
            url = base.format(min_price, max_price, page_num)
            page_cards = await fetch_page_listings(page, url)
            if not page_cards:
                break
            for c in page_cards:
                num = parse_price_to_number(c.price_text)
                if num is None:
                    continue
                if min_price <= num <= max_price:
                    results.append(c)
            await page.wait_for_timeout(700)

        await browser.close()

    seen = set()
    uniq: List[Dict] = []
    for c in results:
        if c.url in seen:
            continue
        seen.add(c.url)
        uniq.append(asdict(c))
    return uniq

def run_cli():
    import argparse, json
    ap = argparse.ArgumentParser(description="Find WA properties $500k–$700k on realestate.com.au")
    ap.add_argument("--min", type=int, default=500000)
    ap.add_argument("--max", type=int, default=700000)
    ap.add_argument("--pages", type=int, default=5)
    ap.add_argument("--out", type=str, default="results_wa_500_700.json")
    args = ap.parse_args()

    data = asyncio.run(find_properties_wa(args.min, args.max, args.pages))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(data)} listings to {args.out}")

if __name__ == "__main__":
    run_cli()