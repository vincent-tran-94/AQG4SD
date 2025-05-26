# Create server parameters for stdio connection
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
import asyncio
from langchain.schema import AIMessage

server_params = StdioServerParameters(
    command="python",
    # Make sure to update to the full absolute path to your math_server.py file
    args=["math_mcp.py"],
)

"""
Communique avec le script math_mcp.py
"""

async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # Get tools
            tools = await load_mcp_tools(session)

            # Create and run the agent
            agent = create_react_agent("openai:gpt-4", tools)
            agent_response = await agent.ainvoke({"messages": "what's (3 + 5) x 12?"})
            
            for message in agent_response['messages']:
                if isinstance(message, AIMessage) and message.content:
                    print(message.content)


if __name__ == "__main__":
    # Run the async function
    asyncio.run(run())