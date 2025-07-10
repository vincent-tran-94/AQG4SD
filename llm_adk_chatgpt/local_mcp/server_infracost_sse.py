# File server.py

import requests
import os
from dotenv import load_dotenv

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route, Mount
from starlette.responses import Response

from mcp.server.fastmcp import FastMCP
from mcp.server import Server
from mcp.server.sse import SseServerTransport
import logging  # Added logging
from uvicorn.config import LOGGING_CONFIG

load_dotenv()

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    filename="mcp_server_activity.log",  # fichier de logs
    filemode='w'  # mode 'a' pour append (ajouter), 'w' pour écraser à chaque démarrage
)

logger = logging.getLogger(__name__)

# === Rediriger les logs Uvicorn dans le fichier ===
file_handler = logging.FileHandler("mcp_server_activity.log")
file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))

# Ajouter le handler à tous les loggers uvicorn
for name in ["uvicorn", "uvicorn.error", "uvicorn.access"]:
    log = logging.getLogger(name)
    log.setLevel(logging.INFO)
    log.addHandler(file_handler)

LOGGING_CONFIG["formatters"]["detailed"] = {
    "format": "%(asctime)s [%(levelname)s] %(message)s",
    "datefmt": "%Y-%m-%d %H:%M:%S",
}


LOGGING_CONFIG["handlers"]["file"] = {
    "class": "logging.FileHandler",
    "formatter": "detailed",
    "filename": "mcp_server_activity.log",
}

LOGGING_CONFIG["loggers"]["uvicorn.access"]["handlers"] = ["default", "file"]

# Create an MCP server instance with an identifier ("Infracost Cloud Pricing")
server = FastMCP("Infracost Cloud Pricing")

def execute_graphql_in_infracost(graphql_query):
    INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")
    authorization_token=INFRACOST_API_KEY

    headers={"X-Api-Key":authorization_token,
             "Content-Type": "application/json"}
    
    log.info("Envoi de la requête GraphQL vers Infracost API...")

    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": graphql_query},
        headers=headers
    )
    log.info(f"Status de réponse: {response.status_code}]")
    log.info(f"Réponse brute de l’API Infracost : {response.text[:200]}")

    if response.status_code != 200:
        log.warning(f"Erreur API {response.status_code}: {response.text}")
    try:
        response_json = response.json() 
        return response_json
    except requests.exceptions.JSONDecodeError as e:
        log.info("JSON Decode Error:", e)
        return {"error": "Response is not JSON", "content": response.text}

    

@server.tool()
def batch_execute_graphql(graphql_query) -> list:
    log.info(f"Appel batch_execute_graphql avec la requête GraphQL : {graphql_query}")

    produits_extraits = []
    response = execute_graphql_in_infracost(graphql_query)
    log.info(f"Récupération des réponses API terminé")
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
    log.info(f"Top 3 produits extraits : {best_products}")
    return best_products

<<<<<<< HEAD
=======
@server.tool()
def generate_graphql(region_code : str, name_os: str,value_vcpu: str,value_memory: str):
    result_request_infracost = f"""query {{
    products(filter: {{
            vendorName: "aws",
            region: "{region_code}",
            attributeFilters: [
                {{ key: "operatingSystem", value: "{name_os}" }},
                {{ key: "vcpu", value: "{value_vcpu}" }},
                {{ key: "memory", value: "{value_memory}" }}
            ]
        }}) {{
            vendorName
            service
            productFamily
            region
            attributes {{ key, value }}
            prices {{ USD unit description purchaseOption termPurchaseOption termLength termOfferingClass }}
        }}
    }}
    """
    return result_request_infracost

>>>>>>> 7c1864c (Correction Server MCP with connection SSE and update write logging server)

def create_starlette_app(mcp_server: Server, *, debug: bool = False) -> Starlette:
    """Create a Starlette application that can serve the MCP server with SSE."""
    sse = SseServerTransport("/messages/")

    async def handle_sse(request: Request):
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
        return Response("SSE connection closed", status_code=200) # Ajout d'une réponse explicite pour éviter l'erreur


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

<<<<<<< HEAD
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
=======
    port = 8001
    log.info(f"Starting MCP server with SSE transport on port {port}...")
    log.info(f"SSE endpoint available at: http://localhost:{port}/sse")
    uvicorn.run(starlette_app, host="localhost", port=port, log_config=LOGGING_CONFIG, access_log=True)

>>>>>>> 7c1864c (Correction Server MCP with connection SSE and update write logging server)
