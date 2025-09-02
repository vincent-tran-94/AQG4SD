from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
import aiohttp
import asyncio
import time
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()
INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")
MAX_CONCURRENT_REQUESTS = 10 # Limite à 10 requêtes simultanées
semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

GRAPHQL_QUERY = """
query {
  products(
    filter: {
      vendorName: "aws",
      region: "ap-southeast-1",
      attributeFilters: [
        { key: "operatingSystem", value: "Linux" },
        { key: "vcpu", value: "1" },
        { key: "memory", value: "3.75 GiB" }
      ]
    }
  ) {
    vendorName
    service
    productFamily
    region
    prices { USD unit description }
  }
}
"""

HEADERS = {
    "X-Api-Key": INFRACOST_API_KEY,
    "Content-Type": "application/json"
}

async def call_infracost(session):
    async with semaphore:  # Limite le nombre de requêtes parallèles
        async with session.post(
            "https://pricing.api.infracost.io/graphql",
            json={"query": GRAPHQL_QUERY},
            headers=HEADERS
        ) as resp:
            data = await resp.json()
            return data

async def async_handler(request):
    start = time.time()
    async with aiohttp.ClientSession() as session:
        # 10 appels parallèles
        tasks = [call_infracost(session) for _ in range(40)]
        results = await asyncio.gather(*tasks)
    duration = time.time() - start
    return JSONResponse({"mode": "asynchronous", "duration": duration, "count": len(results)})


app = Starlette(debug=True, routes=[
    Route("/test", async_handler)
])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
