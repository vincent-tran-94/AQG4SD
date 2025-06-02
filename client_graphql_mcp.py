from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import CallToolResult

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
    try:
        # Vérifie qu'on a bien un contenu texte
        if hasattr(response, "content") and isinstance(response.content, list):
            for item in response.content:
                if hasattr(item, "text"):
                    # On prend le texte du premier TextContent
                    return json.loads(item.text)
        raise ValueError("Contenu JSON introuvable dans CallToolResult.")
    except json.JSONDecodeError as e:
        raise ValueError(f"Erreur de parsing JSON: {e}")


async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            natural_prompt = input("Enter your query : ")

            # Appelle le premier outil
            response = await session.call_tool(
                "generate_and_execute_graphql",
                arguments={"natural_prompt": natural_prompt}
            )

            print("\n=== RÉSULTAT RAW DE LA REQUÊTE ===")
            parsed_response = extract_json_from_calltoolresult(response)
            print(parsed_response)
            print("==================================\n")
            choice = input("Do you want to get the lower price? (yes/no): ").strip().lower()
            if choice in ("oui", "o", "yes", "y"):
                lowest = await session.call_tool(
                    "get_lowest_price",
                    arguments={"response": parsed_response}
                )

                print("\n=== PRODUIT LE MOINS CHER ===")
                parsed_lowest_price = extract_json_from_calltoolresult(lowest)
                print(parsed_lowest_price)
                print("=============================")

if __name__ == "__main__":
    asyncio.run(run())
