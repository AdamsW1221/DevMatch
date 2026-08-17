import asyncio
import httpx
from bs4 import BeautifulSoup

async def test_linkedin_guest_api():
    url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    params = {
        "keywords": "python developer",
        "location": "Worldwide",
        "f_TPR": "r2592000",  # past month
        "start": 0,
    }
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(url, params=params, headers=headers, timeout=10.0)
            print("LinkedIn Guest API status:", r.status_code)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "html.parser")
                job_cards = soup.find_all("li")
                print(f"Found {len(job_cards)} LinkedIn raw cards")
                for card in job_cards[:3]:
                    title_elem = card.find("h3", class_="base-search-card__title")
                    comp_elem = card.find("h4", class_="base-search-card__subtitle")
                    link_elem = card.find("a", class_="base-card__full-link")
                    loc_elem = card.find("span", class_="job-search-card__location")
                    if title_elem and comp_elem:
                        print(" -", title_elem.text.strip(), "@", comp_elem.text.strip(), "|", loc_elem.text.strip() if loc_elem else "", "|", link_elem["href"] if link_elem else "")
        except Exception as e:
            print("LinkedIn Guest API error:", e)

asyncio.run(test_linkedin_guest_api())
