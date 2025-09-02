from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
import requests
import time
import uvicorn
import os
from dotenv import load_dotenv


INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")

load_dotenv()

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

def call_infracost():
    resp = requests.post(
        "https://pricing.api.infracost.io/graphql",
        headers={"X-Api-Key": INFRACOST_API_KEY, "Content-Type": "application/json"},
        json={"query": GRAPHQL_QUERY},
    )
    return resp.json()

def sync_handler(request):
    start = time.time()
    results = []
    for _ in range(40):  # exécuter 40 appels en série
        results.append(call_infracost())
    duration = time.time() - start
    return JSONResponse({"mode": "synchronous", "duration": duration, "count": len(results)})

app = Starlette(debug=True, routes=[
    Route("/test", sync_handler)
])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
