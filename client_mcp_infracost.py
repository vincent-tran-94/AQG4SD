import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from langchain.schema import HumanMessage, SystemMessage, AIMessage

# MCP server parameters
server_params = StdioServerParameters(
    command="python",
    args=["server_mcp_infracost.py"],
)

"""
Client MCP qui communique vers le serveur server_mcp_infracost
Le Client va permettre d'insérer les différents paramètres et va rechercher plusieurs prix différents 
pour les instances AWS en fonction de son besoin. 

Inconvénient: Le LLM renvoie une erreur  si le résultat obtenu de la requête contient des tokens très volumineux  
par exemple si on l'utilsateur veut rechercher le vcpu à 4 et memory à 8 GiB, on obtient beaucoup de résultats 
et peut provoquer un crash au côté client.
"""


async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Load available tools
            tools = await load_mcp_tools(session)

            #Parameters insert by user 
            region = "us-west-2"
            operating_system = "Linux"
            vcpu = "1"
            memory = "3.75 GiB"

            # Call the tool directly with parameters
            tool_result = await session.call_tool(
                "get_cheapest_aws_instances",
                {
                    "region": region,
                    "operating_system": operating_system,
                    "vcpu": vcpu,
                    "memory": memory,
                }
            )

            if not isinstance(tool_result, str):
                try:
                    tool_result_text = json.dumps(tool_result, indent=2)
                except Exception:
                    tool_result_text = str(tool_result)
            else:
                tool_result_text = tool_result

            print("Résultats trouvés: ",tool_result_text)

            # Create agent
            agent = create_react_agent("openai:gpt-4", tools)

            # Let the agent process the result and user request
            agent_response = await agent.ainvoke({
                "messages": [
                    SystemMessage(content="Data received from the Infracost server:"),
                    HumanMessage(content=tool_result_text),
                    HumanMessage(content=f"Get me the 3 cheapest AWS instances for {tool_result_text}")
                ]
            })

            # Print final agent output
            for message in agent_response["messages"]:
                if isinstance(message, AIMessage) and message.content:
                    print(message.content)

if __name__ == "__main__":
    asyncio.run(run())
