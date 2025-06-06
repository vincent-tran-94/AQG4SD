from mcp.server.fastmcp import FastMCP
from generate_graphql_query import generate_graphql_queries, batch_execute_graphql, get_schema_ec2, get_all_lowest_prices

from mcp.server.sse import SseServerTransport
from mcp.server import Server
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Mount, Route
import uvicorn

import logging
import json

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    filename='server_mcp.log',  # fichier de logs
    filemode='w'  # mode 'a' pour append (ajouter), 'w' pour écraser à chaque démarrage
)
logger = logging.getLogger(__name__)

"""
Serveur MCP qui va permettre d'interroger des requêtes GraphQL à travers l'API Infracost
le serveur va retourner une réponse qui contient une liste des produits en fonction leur offres de prix 
désigné par le client
"""

# Création du serveur
server = FastMCP("Infracost GraphQL Server")

# Outil principal : générer et exécuter une requête GraphQL à partir d’un prompt 
# On retourne le résultat du prix une fois fait
@server.tool(name="generate_and_execute_graphql", description="Génère un ou plusieurs requêtes GraphQL à partir d'un prompt naturel, l'exécute, et retourne le résultat.")
def generate_and_execute_graphql(natural_prompt):
    logger.debug("--- Importation de schema en cours---")
    schema = get_schema_ec2()
    logger.debug("--- Importation de schema terminé---")

    logger.debug("--- Génération graphql queries---")
    graphql_queries = generate_graphql_queries(natural_prompt, schema)
    logger.debug("--- Génération graphql queries terminé---")

    logger.debug("--- Résultats de graphql en cours---")
    results = batch_execute_graphql(graphql_queries)
    logger.debug("--- Résultats de graphql terminé---")

    # Enregistrement sur un fichier json pour stocker tout les résultats 
    with open('multiple_graphql_results.json', 'w') as f:
        json.dump(results, f, indent=2)

    #Exctraction du prix le plus bas si l'utilisateur souhaitera de lui demander
    logger.debug("--- Récupération du prix en cours ---")
    result = get_all_lowest_prices(results)
    logger.debug("--- Résultats de graphql terminé---")

    return result

#Application qui va servir la connexion SSE directement au serveur MCP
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
    #server.run()
    mcp_server = server._mcp_server
    
    # Create Starlette app with SSE support
    starlette_app = create_starlette_app(mcp_server, debug=True)
    
    port = 8080
    print(f"Starting MCP server with SSE transport on port {port}...")
    print(f"SSE endpoint available at: http://localhost:{port}/sse")
    
    # Run the server using uvicorn
    uvicorn.run(starlette_app, host="0.0.0.0", port=port)