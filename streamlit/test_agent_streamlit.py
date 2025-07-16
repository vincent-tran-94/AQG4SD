# agent.py
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from langchain.schema import AIMessage
import os

OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")

server_params = StdioServerParameters(
    command="python",
    args=["test_server_stdio.py"],
)

async def ask_math_question(question: str) -> str:
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)
            agent = create_react_agent("openai:gpt-4", tools)
            response = await agent.ainvoke({"messages": question})

            for message in response["messages"]:
                if isinstance(message, AIMessage) and message.content:
                    return message.content
    return "No response from agent."

# Pour test en ligne de commande
if __name__ == "__main__":
    print(asyncio.run(ask_math_question("what's (3 + 5) x 12?")))
