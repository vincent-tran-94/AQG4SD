
"""
TESTS des prompts utilisés 
Exemple d'un requête qui fonctionne: (2 requêtes et 0 requête vide):
Get AWS instances in Singapore with Linux that have 1 vCPU and memory have 3.75 GiB RAM with 
each prices and in Las Vegas with Linux that have 1 vCPU and memory have 3.75 GiB wih each prices. 

Autre exemple qui fonctionne: (4 requêtes <=> 2 requêtes vides):
Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 2, and memory is between 2 GiB and 4 GiB with each prices.

Exemple d'un requête qui bloque et n'arrive pas à faire l'appel de l'outil: (18 requêtes <=> 3 requêtes vides):
Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 4, and memory is between 4 GiB and 8 GiB with each prices.
"""


from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from generate_graphql_query import get_all_lowest_prices
#from server_graphql_mcp import generate_and_execute_graphql
from mcp.types import CallToolResult
import asyncio
import logging
import json

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    filename='client_mcp.log',  # fichier de logs
    filemode='w'  # mode 'a' pour append (ajouter), 'w' pour écraser à chaque démarrage
)

logger = logging.getLogger(__name__)

# Paramètres du serveur
server_params = StdioServerParameters(
    command="python",
    args=["server_graphql_mcp.py"]
)



def extract_multiple_json_from_calltoolresult(response: CallToolResult):
    """
    Concatène tous les TextContent.text et extrait plusieurs objets JSON consécutifs si nécessaire.
    """
    if not hasattr(response, "content") or not isinstance(response.content, list):
        raise ValueError("Le contenu de CallToolResult est absent ou invalide.")

    full_text = ""
    for item in response.content:
        if hasattr(item, "text"):
            full_text += item.text.strip()

    # Décodage multiple de JSON dans une seule chaîne
    decoder = json.JSONDecoder()
    idx = 0
    results = []

    while idx < len(full_text):
        try:
            obj, offset = decoder.raw_decode(full_text, idx)
            results.append(obj)
            idx += offset
            # Ignore les espaces ou sauts de lignes entre les JSON
            while idx < len(full_text) and full_text[idx].isspace():
                idx += 1
        except json.JSONDecodeError:
            break  # Fini ou corrompu

    if not results:
        raise ValueError("Aucun JSON valide trouvé dans le contenu concaténé.")

    return results


"""
Client MCP qui communique vers le serveur server_mcp_infracost
Le Client va permettre d'insérer les différents paramètres  et va rechercher le prix le moins cher"
pour les instances AWS en fonction de son besoin. 
"""

async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            natural_prompt = input("Enter your query : ")
            logger.debug("--- Call response tool loading ...---")

            #Obligatoire de mettre car le client doit recevoir les résultats dessus
            #Inconvénient: Blocage lors de renvoi des résultats si on génère trop de requêtes
            responses = await session.call_tool(
                "generate_and_execute_graphql",
                arguments={"natural_prompt": natural_prompt}
            )
            #responses = generate_and_execute_graphql(natural_prompt)
            results = extract_multiple_json_from_calltoolresult(responses)

            logger.debug(f"--- Response {results}")
            logger.debug("--- Call response finished---")

            print("\n=== ECRITURE des requêtes terminé ===")
            print("==================================\n")

            choice = input("Do you want to get the lower price? (unit: Hrs) (yes/no): ").strip().lower()
            if choice in ("oui", "o", "yes", "y"):
                logger.debug("--- Get lower price loading ...---")
                response_price = get_all_lowest_prices(results)

                print("\n=== PRODUIT LE MOINS CHER ===")
                print(response_price)
                logger.debug(f"Response price: {response_price}")
                logger.debug("--- Get lower price finished...---")
                print("=============================")



if __name__ == "__main__":
    asyncio.run(run())
