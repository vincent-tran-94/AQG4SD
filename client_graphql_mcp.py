
"""
TESTS des prompts utilisés 
Exemple n°1 d'un requête qui fonctionne: (2 requêtes et 0 requête vide):
Get AWS instances in Singapore with Linux that have 1 vCPU and memory have 3.75 GiB RAM with each prices and in Las Vegas with Linux that have 1 vCPU and memory have 3.75 GiB wih each prices. 

Exemple n°2: qui fonctionne: (4 requêtes <=> 2 requêtes vides):
Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 2, and memory is between 2 GiB and 4 GiB with each prices.

Exemple n°3: Requête qui bloque et n'arrive pas à faire l'appel de l'outil: (18 requêtes <=> 3 requêtes vides):
Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 4, and memory is between 4 GiB and 8 GiB with each prices.
Reussi à récupérer avec la connexion SSE que la connexion STDIO
Solution: https://medium.com/@vkrishnan9074/mcp-clients-stdio-vs-sse-a53843d9aabb

"""


from mcp import ClientSession
from mcp.client.sse import sse_client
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
            print("\n=== Traitement des requêtes en cours ===")
            logger.debug("--- Call response tool loading ...---")

            #Obligatoire de mettre car le client doit recevoir les résultats dessus
            #Blocage avec la connexion STDIO lors de renvoi des résultats si on génère trop de requêtes
            #Reussi à récupérer les réponses avec la connexion SSE
            #Solution: https://medium.com/@vkrishnan9074/mcp-clients-stdio-vs-sse-a53843d9aabb

            #Appel de l'outil generate and execute graphql et on récupére le prix le moins cher appelé get_price_call
            get_price_call = await session.call_tool(
                "generate_and_execute_graphql",
                arguments={"natural_prompt": natural_prompt}
            )
            logger.debug(f"Response pricing: {get_price_call}")

            #Concatène la liste des produits disponibles des services
            get_price_parsing = extract_multiple_json_from_calltoolresult(get_price_call)

            print("\n=== ECRITURE des requêtes terminé ===")

            #Lecture des résultats de produits 
            with open('multiple_graphql_results.json', 'r') as f:
                results = json.load(f)

            print("\n=== Résultats de graphql récupérés (Limit 100 caractères): ===")
            print(json.dumps(results)[:100])
            logger.debug(f"Response list products: {results}")
            logger.debug("--- Call response finished---")

            print("\n=== LECTURE des requêtes terminé ===")
            print("==============================")

            #Demande à l'uilisateur du client si il souhaite d'obtenir le prix le moins cher par rapport à la liste de services 
            choice = input("Do you want to get the lower price? (unit: Hrs) (yes/no): ").strip().lower()
            if choice in ("oui", "o", "yes", "y"):
                logger.debug("--- Get lower price loading ...---")
            
                print("\n=== PRODUIT LE MOINS CHER ===")
                print(get_price_parsing)
                logger.debug(f"Response price: {get_price_parsing}")
                logger.debug("--- Get lower price finished...---")
                print("\n=== FIN EXECUTION ===")
                print("=============================")



if __name__ == "__main__":
    asyncio.run(run())
    