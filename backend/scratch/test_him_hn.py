import asyncio
import httpx
from app.infrastructure.jobs.providers.himalayas import HimalayasProvider
from app.infrastructure.jobs.providers.hackernews import HackerNewsProvider

async def test_single_providers():
    async with httpx.AsyncClient() as client:
        him = HimalayasProvider(client)
        him_jobs = await him.search("Python")
        print(f"Himalayas returned: {len(him_jobs)} jobs")
        if him_jobs:
            print("Himalayas sample:", him_jobs[0].title, "@", him_jobs[0].company)

        hn = HackerNewsProvider(client)
        hn_jobs = await hn.search("Python")
        print(f"HackerNews returned: {len(hn_jobs)} jobs")
        if hn_jobs:
            print("HackerNews sample:", hn_jobs[0].title, "@", hn_jobs[0].company)

asyncio.run(test_single_providers())
