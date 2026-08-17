import asyncio
import httpx

async def test_hn_queries():
    async with httpx.AsyncClient() as client:
        # Search comments with query
        r1 = await client.get("https://hn.algolia.com/api/v1/search?query=who+is+hiring&tags=comment&hitsPerPage=5")
        print("HN search comments:", len(r1.json().get("hits", [])))
        if r1.json().get("hits"):
            print("HN sample comment:", r1.json()["hits"][0].get("comment_text", "")[:120])

        # Search story
        r2 = await client.get("https://hn.algolia.com/api/v1/search?query=Ask+HN:+Who+is+hiring&tags=story&hitsPerPage=1")
        hits = r2.json().get("hits", [])
        if hits:
            story_id = hits[0].get("objectID")
            print(f"Latest Who is hiring story ID: {story_id}, title: {hits[0].get('title')}")
            # Get comments of that story
            r3 = await client.get(f"https://hn.algolia.com/api/v1/search?tags=comment,story_{story_id}&hitsPerPage=20")
            story_comments = r3.json().get("hits", [])
            print(f"Comments in latest story: {len(story_comments)}")
            if story_comments:
                print("First comment:", story_comments[0].get("comment_text")[:120])

asyncio.run(test_hn_queries())
