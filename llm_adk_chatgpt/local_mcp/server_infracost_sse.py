# File server.py

import requests
import os
from dotenv import load_dotenv

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route, Mount

from mcp.server.fastmcp import FastMCP
from mcp.server import Server
from mcp.server.sse import SseServerTransport
import logging  # Added logging

load_dotenv()

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    filename="mcp_server_activity.log",  # fichier de logs
    filemode='w'  # mode 'a' pour append (ajouter), 'w' pour écraser à chaque démarrage
)

logger = logging.getLogger(__name__)
# Create an MCP server instance with an identifier ("Infracost Cloud Pricing")
server = FastMCP("Infracost Cloud Pricing")

def execute_graphql_in_infracost(graphql_query):
    INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")
    authorization_token=INFRACOST_API_KEY

    headers={"X-Api-Key":authorization_token,
             "Content-Type": "application/json"}
    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": graphql_query},
        headers=headers
    )
    if response.status_code != 200:
        return f"Erreur {response.status_code}: {response.text}"

    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        logger.info("JSON Decode Error:", e)
        return {"error": "Response is not JSON", "content": response.text}

    

@server.tool()
def batch_execute_graphql(graphql_query) -> list:
    produits_extraits = []
    response = execute_graphql_in_infracost(graphql_query)
    for produit in response["data"]["products"]:
        region = produit.get("region", "")
        instance_type = ""
        memory = ""
        operating_system = ""
        storage = ""
    
        # Extraction des attributs
        for attr in produit.get("attributes", []):
            if attr["key"] == "instanceType":
                instance_type = attr["value"]
            elif attr["key"] == "memory":
                memory = attr["value"]
            elif attr["key"] == "operatingSystem":
                operating_system = attr["value"]
            elif attr["key"] == "storage":
                storage = attr["value"]
    
        # Extraction des prix
        for price in produit.get("prices", []):
            try:
                prix_val = float(price.get("USD", "0"))
            except ValueError:
                continue
            
            if prix_val > 0 and price.get("unit") == "Hrs":
                produits_extraits.append({
                    "prix": prix_val,
                    "unit": price.get("unit"),
                    "region": region,
                    "description": price.get("description", ""),
                    "instance_type": instance_type,
                    "memory": memory,
                    "os": operating_system,
                    "storage": storage
                })

    #Prix le moins cher
    lower_price = sorted(produits_extraits, key=lambda x: x["prix"])

    #Prendre le meilleur produit pour chaque requête
    best_products = lower_price[:3]
    return best_products


def create_starlette_app(mcp_server: Server, *, debug: bool = False) -> Starlette:
    """Create a Starlette application that can serve the MCP server with SSE."""
    sse = SseServerTransport("/messages/")

    async def handle_sse(request: Request) -> None:
        async with sse.connect_sse(
                request.scope,
                request.receive,
                request._send,
        ) as (read_stream, write_stream):
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options(),
            )

    return Starlette(
        debug=debug,
        routes=[
            Route("/sse", endpoint=handle_sse),
            Mount("/messages/", app=sse.handle_post_message),
        ],
    )


if __name__ == "__main__":
    # mcp_server = server._mcp_server
    # # Create Starlette app with SSE support
    # starlette_app = create_starlette_app(mcp_server, debug=True)

    # port = 8001
    # logger.info(f"Starting MCP server with SSE transport on port {port}...")
    # logger.info(f"SSE endpoint available at: http://localhost:{port}/sse")
    # uvicorn.run(starlette_app, host="localhost", port=port)
    graphql_query = """
query {
  products(
    filter: {
      vendorName: "aws",
      region: "us-west-2",
      attributeFilters: [
        { key: "operatingSystem", value: "Windows" },
        { key: "vcpu", value: "2" },
        { key: "memory", value: "3.75 GiB" }
      ]
    }
    ) {
    vendorName
    service
    productFamily
    region
    attributes { key, value }
    prices { USD unit description purchaseOption termPurchaseOption termLength termOfferingClass }
  }
}
"""
print(execute_graphql_in_infracost(graphql_query))