import asyncio
import httpx

async def smoke_test():
    async with httpx.AsyncClient() as client:
        # Test OpenAPI docs endpoint
        try:
            r = await client.get("http://localhost:8000/docs")
            print("Backend /docs status:", r.status_code)
        except Exception as e:
            print("Backend check failed:", e)

asyncio.run(smoke_test())
