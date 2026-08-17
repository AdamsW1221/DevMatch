import asyncio
import httpx

async def test_frontend():
    async with httpx.AsyncClient() as client:
        # Check standard vite port 5173 or 3000
        for port in [5173, 3000]:
            try:
                r = await client.get(f"http://localhost:{port}/favicon.svg")
                print(f"Port {port} /favicon.svg status:", r.status_code)
                if r.status_code == 200:
                    print("SVG Content preview:", r.text[:80])
            except Exception as e:
                print(f"Port {port} connection:", e)

asyncio.run(test_frontend())
