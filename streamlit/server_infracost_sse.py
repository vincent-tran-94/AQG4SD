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

import json
from pathlib import Path

NAME_OUTPUT_FILE = "results_output_request_infracost.json"
OUTPUT_FILE = Path(NAME_OUTPUT_FILE)


load_dotenv()

def setup_logging(
    log_filename: str = "mcp_server_activity.log",
    level: int = logging.DEBUG,
    filemode: str = "w"
) -> logging.Logger:
    """
    Configure and return a logger writing to `log_filename`.
    Also sets up Uvicorn loggers to write to the same file.
    """
    # Configure global logging
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        filename=log_filename,
        filemode=filemode,
    )

    # Create main logger for current module
    logger = logging.getLogger(__name__)
    logger.setLevel(level)

    # Avoid duplicate handlers
    if not logger.handlers:
        file_handler = logging.FileHandler(log_filename, mode='a', encoding='utf-8')
        file_handler.setLevel(level)
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Also configure Uvicorn loggers
    for name in ["uvicorn", "uvicorn.error", "uvicorn.access"]:
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.setLevel(level)
        uvicorn_logger.addHandler(file_handler)

    # Optional: also configure the Uvicorn LOGGING_CONFIG if needed
    LOGGING_CONFIG["formatters"]["detailed"] = {
        "format": "%(asctime)s [%(levelname)s] %(message)s",
        "datefmt": "%Y-%m-%d %H:%M:%S",
    }

    LOGGING_CONFIG["handlers"]["file"] = {
        "class": "logging.FileHandler",
        "formatter": "detailed",
        "filename": log_filename,
    }

    LOGGING_CONFIG["loggers"]["uvicorn.access"]["handlers"] = ["default", "file"]

    return logger

logger = setup_logging()

# Create an MCP server instance with an identifier ("Infracost Cloud Pricing")
server = FastMCP("Infracost Cloud Pricing")

def execute_graphql_in_infracost(graphql_query):
    INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")
    authorization_token=INFRACOST_API_KEY

    headers={"X-Api-Key":authorization_token,
             "Content-Type": "application/json"}
    
    logger.info("Envoi de la requête GraphQL vers Infracost API...")

    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": graphql_query},
        headers=headers
    )
    logger.info(f"Status de réponse: {response.status_code}")
    logger.info(f"Réponse brute de l’API Infracost : {response.text[:200]}")

    if response.status_code != 200:
        logger.warning(f"Erreur API {response.status_code}: {response.text}")
    try:
        response_json = response.json() 
        return response_json
    except requests.exceptions.JSONDecodeError as e:
        logger.info("JSON Decode Error:", e)
        return {"error": "Response is not JSON", "content": response.text}

    

"""
Fonction de LECTURE avec les critères de sélection: 
- Limite de valeur spécifié par l'utilisateur (Default par 3) (Non défini pour l'instant) 
=> limit_number_products: Optional[int] = None
- Ordre donné (décroissant, croissant: Plus cher, moins ) (Default ordre croissant)

Il n'est pas recommandé d'imposer une limite de valeur, car, par exemple, si l'on 
compare deux régions et qu'on spécifie deux valeurs de prix par région, 
les résultats ne seront retournés que pour une seule région, et non pour les deux
"""
def read_and_get_global_cheapest(file_path=NAME_OUTPUT_FILE, ascending: bool = True):
    all_products = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                produit = json.loads(line.strip())
                all_products.append(produit)
            except json.JSONDecodeError:
                continue

    produits_tries = sorted(all_products, key=lambda x: x["prix"], reverse=not ascending)
    ordre = "croissants" if ascending else "décroissants"
    logger.info(f"Top des meilleurs prix {ordre} : {str(produits_tries[:10])}")
    return produits_tries

"""
La fonction batch_execute_graphql ne réalise aucune agrégation finale:
elle se contente de récupérer uniquement les trois prix les plus bas par requête. 
Par ailleurs, la limitation des valeurs avant l'exécution des requêtes ne devrait pas être définie via un paramètre. 
En effet, si l'utilisateur demande un grand nombre de produits avec une plage de mémoire ou de vCPU, 
cela peut entraîner des erreurs liées à la limite de tokens lors de la transmission de la réponse du serveur vers le client
"""
def batch_execute_graphql(graphql_query) -> None:
    logger.info(f"Appel batch_execute_graphql avec la requête GraphQL : {graphql_query}")

    prices_and_products_extraits = []
    response = execute_graphql_in_infracost(graphql_query)
    logger.info(f"Récupération des réponses API terminé")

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

        # Extraction des prix valides
        for price in produit.get("prices", []):
            try:
                prix_val = float(price.get("USD", "0"))
            except ValueError:
                continue

            if prix_val > 0 and price.get("unit") == "Hrs":
                prices_and_products_extraits.append({
                    "prix": prix_val,
                    "unit": price.get("unit"),
                    "region": region,
                    "description": price.get("description", ""),
                    "instance_type": instance_type,
                    "memory": memory,
                    "os": operating_system,
                    "storage": storage
                })

    # Top 5 local
    lower_price = sorted(prices_and_products_extraits, key=lambda x: x["prix"])
    best_products = lower_price[:3] #Limitation du nombre de produits extraits par exécution de requête

    # Écriture dans le fichier temporaire de stockage global 
    seen = set()  # Pour stocker les produits écrits dans cette session
    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        for produit in best_products:
            ligne_json = json.dumps(produit)
            if ligne_json not in seen:
                f.write(ligne_json + "\n")
                seen.add(ligne_json)
    logger.info(f"Top 3 produits extraits : {str(best_products[:10])}")

# Fonction de nettoyage pour chaque appel d'outil
def reset_result_file(file_path=NAME_OUTPUT_FILE):
    Path(file_path).write_text("")
    logger.info("Fichier de résultats réinitialisé.")

@server.tool()
def process_user_query(all_graphql_queries: list[str], ascending: bool = True):
    logger.info("Démarrage de l'appel de outil.")
    reset_result_file()  #Nettoyage des services pour chaque traitement de requête par utilisateur

    for gql_query in all_graphql_queries: #Exécution de chaque sous requête de combinaison possible
        batch_execute_graphql(gql_query)

    final_results = read_and_get_global_cheapest(ascending=ascending) #Découverte de Services disponibles
    return final_results #Sélection de Services en fonction de la demande par l'utilisateur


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
    mcp_server = server._mcp_server
    # # Create Starlette app with SSE support
    starlette_app = create_starlette_app(mcp_server, debug=True)

    port = 8001
    logger.info(f"Starting MCP server with SSE transport on port {port}...")
    logger.info(f"SSE endpoint available at: http://localhost:{port}/sse")
    uvicorn.run(starlette_app, host="localhost", port=port, log_config=LOGGING_CONFIG, access_log=True)




