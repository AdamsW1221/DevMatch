import asyncio
import httpx
from bs4 import BeautifulSoup

async def test_linkedin_remote():
    url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    params = {
        "keywords": "react fastapi developer",
        "location": "United States",
        "f_WT": "2",  # Remote filter in LinkedIn
        "f_TPR": "r2592000",
        "start": 0,
    }
    async with httpx.AsyncClient() as client:
        r = await client.get(url, params=params, headers=headers, timeout=10.0)
        print("LinkedIn Remote status:", r.status_code)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            cards = soup.find_all("li")
            print("Found remote cards:", len(cards))
            for c in cards[:5]:
                t = c.find("h3", class_="base-search-card__title")
                comp = c.find("h4", class_="base-search-card__subtitle")
                loc = c.find("span", class_="job-search-card__location")
                date = c.find("time", class_="job-search-card__listdate") or c.find("time")
                link = c.find("a", class_="base-card__full-link")
                if t and comp:
                    print(f" - {t.text.strip()} @ {comp.text.strip()} ({loc.text.strip() if loc else ''}) [{date.text.strip() if date else ''}]")
                    if link:
                        print(f"   URL: {link.get('href', '')[:70]}...")

asyncio.run(test_linkedin_remote())
