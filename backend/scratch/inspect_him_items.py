import asyncio
import httpx

async def inspect_him():
    async with httpx.AsyncClient() as client:
        r = await client.get("https://himalayas.app/jobs/api?limit=5")
        jobs = r.json().get("jobs", [])
        for j in jobs:
            print("Title:", j.get("title"))
            print("Categories:", j.get("categories"))
            print("Excerpt:", j.get("excerpt")[:80])

asyncio.run(inspect_him())
