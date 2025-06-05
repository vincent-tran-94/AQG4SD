
"""
TESTS des prompts utilisés 
Exemple n°1 d'un requête qui fonctionne: (2 requêtes et 0 requête vide):
Get AWS instances in Singapore with Linux that have 1 vCPU and memory have 3.75 GiB RAM with each prices and in Las Vegas with Linux that have 1 vCPU and memory have 3.75 GiB wih each prices. 

Exemple n°2: qui fonctionne: (4 requêtes <=> 2 requêtes vides):
Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 2, and memory is between 2 GiB and 4 GiB with each prices.

Exemple n°3: d'un requête qui bloque et n'arrive pas à faire l'appel de l'outil: (18 requêtes <=> 3 requêtes vides):
Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 4, and memory is between 4 GiB and 8 GiB with each prices.
Reussi à récupérer avec la connexion SSE que la connexion STDIO
Solution: https://medium.com/@vkrishnan9074/mcp-clients-stdio-vs-sse-a53843d9aabb
"""


from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
from generate_graphql_query import get_all_lowest_prices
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



def extract_multiple_json_from_calltoolresult(response):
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
    server_url = "http://localhost:8080/sse"
    
    print(f"Connecting to SSE server at {server_url}...")
    async with sse_client(url=server_url) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()

            natural_prompt = input("Enter your query : ")
            logger.debug("--- Call response tool loading ...---")

            #Obligatoire de mettre car le client doit recevoir les résultats dessus
            #Inconvénient: Blocage lors de renvoi des résultats si on génère trop de requêtes
            #Reussi à récupérer avec la connexion SSE que la connexion STDIO
            #Solution: https://medium.com/@vkrishnan9074/mcp-clients-stdio-vs-sse-a53843d9aabb
            responses = await session.call_tool(
                "generate_and_execute_graphql",
                arguments={"natural_prompt": natural_prompt}
            )
            logger.debug(responses)
            results = extract_multiple_json_from_calltoolresult(responses)
            logger.debug("--- Call response finished---")
            print(results)

            print("\n=== ECRITURE des requêtes terminé ===")
            print("==============================")

            choice = input("Do you want to get the lower price? (unit: Hrs) (yes/no): ").strip().lower()
            if choice in ("oui", "o", "yes", "y"):
                logger.debug("--- Get lower price loading ...---")

                #Pour le troisième exemple, erreur de synchronisation de tâches car il n'arrive pas à retourner 
                #le résultat du prix SACHANT qu'on a récupéré le résultat de la liste de services
                get_lower_price_dict = await session.call_tool(
                    "get_lowest_price",
                    arguments={"response": results}
                )
                print(get_lower_price_dict)
                get_lower_price_parsing = extract_multiple_json_from_calltoolresult(get_lower_price_dict)

                print("\n=== PRODUIT LE MOINS CHER ===")
                print(get_lower_price_parsing)
                logger.debug(f"Response price: {get_lower_price_parsing}")
                logger.debug("--- Get lower price finished...---")
                print("=============================")


if __name__ == "__main__":
    asyncio.run(run())
    