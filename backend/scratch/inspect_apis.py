import asyncio
import httpx

async def inspect_raw():
    async with httpx.AsyncClient() as client:
        # Himalayas
        r1 = await client.get("https://himalayas.app/jobs/api?limit=5")
        print("Himalayas status:", r1.status_code)
        if r1.status_code == 200:
            print("Himalayas keys:", list(r1.json().keys()))
            data = r1.json().get("data") or r1.json().get("jobs") or r1.json()
            if isinstance(data, list) and data:
                print("Himalayas item sample keys:", list(data[0].keys()))

        # HN
        r2 = await client.get("https://hn.algolia.com/api/v1/search_by_date?tags=comment,author_whoishiring&hitsPerPage=5")
        print("HN status:", r2.status_code)
        if r2.status_code == 200:
            print("HN keys:", list(r2.json().keys()))
            hits = r2.json().get("hits", [])
            print(f"HN hits count: {len(hits)}")
            if hits:
                print("HN first hit text sample:", hits[0].get("comment_text")[:100])

asyncio.run(inspect_raw())
