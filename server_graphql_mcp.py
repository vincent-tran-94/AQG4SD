from mcp.server.fastmcp import FastMCP
from generate_graphql_query import generate_graphql_queries, batch_execute_graphql, get_schema_ec2, get_all_lowest_prices, execute_graphql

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

    with open('multiple_graphql_results.json', 'w') as f:
        json.dump(results, f, indent=2)

    return results


# Outil pour extraire le produit au prix le plus bas
# @server.tool(name="get_lowest_price", description="Extrait le produit avec le prix le plus bas depuis une réponse GraphQL d'Infracost.")
# def get_lowest_price(response):
#     result = get_all_lowest_prices(response)
    
#     with open('get_lower_price.json', 'w') as f:
#         json.dump(result, f, indent=2)

if __name__ == "__main__":
    server.run()
