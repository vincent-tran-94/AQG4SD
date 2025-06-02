from mcp.server.fastmcp import FastMCP
from generate_graphql_query import generate_graphql_from_prompt, execute_graphql, get_schema_ec2, get_absolute_lower_price

# Création du serveur
server = FastMCP("Infracost GraphQL Server")

"""
Serveur MCP qui va permettre d'interroger des requêtes GraphQL à travers l'API Infracost
le serveur va retourner une réponse qui contient une liste des produits en fonction leur offres de prix 
désigné par le client
"""


# Outil principal : générer et exécuter une requête GraphQL à partir d’un prompt
@server.tool(name="generate_and_execute_graphql", description="Génère une requête GraphQL à partir d'un prompt naturel, l'exécute, et retourne le résultat.")
def generate_and_execute_graphql(natural_prompt):
    schema = get_schema_ec2()
    graphql_query = generate_graphql_from_prompt(natural_prompt, schema)
    response = execute_graphql(graphql_query)
    return response

# Outil pour extraire le produit au prix le plus bas
@server.tool(name="get_lowest_price", description="Extrait le produit avec le prix le plus bas depuis une réponse GraphQL d'Infracost.")
def get_lowest_price(response):
    result = get_absolute_lower_price(response)
    return result or {"error": "Aucun produit valide trouvé."}

if __name__ == "__main__":
    server.run()
