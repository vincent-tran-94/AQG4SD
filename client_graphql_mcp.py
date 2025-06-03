from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import CallToolResult
from server_graphql_mcp import logger

import asyncio
import json

# Paramètres du serveur
server_params = StdioServerParameters(
    command="python",
    args=["server_graphql_mcp.py"]
)

"""
Client MCP qui communique vers le serveur server_mcp_infracost
Le Client va permettre d'insérer les différents paramètres  et va rechercher le prix le moins cher"
pour les instances AWS en fonction de son besoin. 
"""

def extract_json_from_calltoolresult(response: CallToolResult):
    """
    Extrait et parse du JSON depuis un objet CallToolResult
    """
    results = []
    try:
        # Vérifie qu'on a bien un contenu texte
        if hasattr(response, "content") and isinstance(response.content, list):
            for item in response.content:
                if hasattr(item, "text"):
                    # On prend le texte du premier TextContent
                    data = json.loads(item.text)
                    results.append(data)
        raise ValueError("Contenu JSON introuvable dans CallToolResult.")
    except json.JSONDecodeError as e:
        raise ValueError(f"Erreur de parsing JSON: {e}")
    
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


async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            natural_prompt = input("Enter your query : ")

            # Appelle le premier outil
            """
            Erreur il n'arrive pas à lancer ce debug à cause du surchage de requête
            Forcément il ne pourrait pas être appelé l'outil de cette fonction

            Exemple d'un requête qui marche: (2 requêtes)
            Get AWS instances in Singapore with Linux that have 1 vCPU and memory have 3.75 GiB RAM with 
            each prices and in Las Vegas with Linux that have 1 vCPU and memory have 3.75 GiB wih each prices. 
            
            
            Exemple d'un requête qui ne marche pas et n'arrive pas à faire l'appel: (18 requêtes à utiliser)
            Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 4, and 
            memory is between 4 GiB and 8 GiB with each prices.
            """
            logger.debug("--- Call all results graphql queries loading ---")
            response = await session.call_tool(
                "generate_and_execute_graphql",
                arguments={"natural_prompt": natural_prompt}
            )
            logger.debug("--- Call all results graphql queries termined ---")

            results = extract_multiple_json_from_calltoolresult(response)

            with open('multiple_graphql_results.json', 'w') as f1:
                json.dump(results, f1, indent=2)

            print("\n=== ECRITURE des requêtes terminé ===")
            print("==================================\n")
            choice = input("Do you want to get the lower price? (unit: Hrs) (yes/no): ").strip().lower()
            if choice in ("oui", "o", "yes", "y"):
                lowest = await session.call_tool(
                    "get_lowest_price",
                    arguments={"response": results}
                )

                print("\n=== PRODUIT LE MOINS CHER ===")
                parsed_lowest_price = extract_multiple_json_from_calltoolresult(lowest)
                print(parsed_lowest_price)
                print("=============================")

if __name__ == "__main__":
    asyncio.run(run())
