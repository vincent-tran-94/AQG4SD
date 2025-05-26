from langgraph.prebuilt import create_react_agent
from langchain.schema import AIMessage
import asyncio
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

"""
Communique avec le script weather_mcp.py
"""

async def run():
    async with streamablehttp_client("http://localhost:8000/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            tools = await load_mcp_tools(session)

            agent = create_react_agent("openai:gpt-4", tools)
            weather_response = await agent.ainvoke({"messages": "what is the weather in nyc?"})

            for message in weather_response['messages']:
                if isinstance(message, AIMessage) and message.content:
                    print(message.content)



if __name__ == "__main__":
    # Run the async function
    asyncio.run(run())