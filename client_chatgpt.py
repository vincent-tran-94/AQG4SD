import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI
import os

OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")

# Configuration du serveur de calcul (MCP via stdin/stdout)
server_params = StdioServerParameters(
    command="python",
    args=["server_mcp.py"],
    env=None
)

# Définition de la fonction que le modèle peut appeler
openai_tools = [
    {
        "type": "function",
        "function": {
            "name": "evaluate_expression",
            "description": "Évalue une expression mathématique et renvoie le résultat.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"]
            }
        }
    }
]

"""
Communique avec le script server_mcp.py
"""

async def run():
    user_query = input("Posez une question (ex : 'Combien font 8 fois 9 ?') : ")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("\n=== Outils disponibles côté serveur ===")
            for tool in tools:
                print(f"- {tool}")
            print("========================================\n")

            openai_client = OpenAI(api_key=OPENAI_API_KEY)

            # Envoie initial de la requête à GPT-4
            response = openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": user_query}
                ],
                tools=openai_tools,
                tool_choice="auto",
            )

            message = response.choices[0].message

            # GPT a-t-il voulu appeler un outil ?
            if response.choices[0].finish_reason == "tool_calls":
                for tool_call in message.tool_calls:
                    if tool_call.function.name == "evaluate_expression":
                        try:
                            args = json.loads(tool_call.function.arguments)
                            result = await session.call_tool("evaluate_expression", arguments=args)
                            # Renvoi du résultat à GPT
                            follow_up = openai_client.chat.completions.create(
                                model="gpt-4",
                                messages=[
                                    {"role": "user", "content": user_query},
                                    message,
                                    {
                                        "role": "tool",
                                        "tool_call_id": tool_call.id,
                                        "content": str(result),
                                    }
                                ],
                            )
                            final_answer = follow_up.choices[0].message.content
                        except Exception as e:
                            final_answer = f"Erreur lors de l’appel de l’outil : {e}"
            else:
                final_answer = message.content

            # Affichage du résultat
            print("\n=== Réponse de l’assistant ===")
            print(final_answer)
            print("===============================\n")

if __name__ == "__main__":
    asyncio.run(run())
