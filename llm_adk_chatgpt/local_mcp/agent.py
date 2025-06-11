from google.adk.models.lite_llm import LiteLlm
from pathlib import Path
import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from local_mcp.utils.custom_adk_patches import CustomMCPToolset as MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioServerParameters
from local_mcp.prompt import DB_MCP_PROMPT

PATH_TO_YOUR_MCP_SERVER_SCRIPT = str((Path(__file__).parent / "server.py").resolve())

load_dotenv()
OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
MODEL_GPT_4O = "openai/gpt-4o"


root_agent = Agent(
    name="db_mcp_client_agent",
    model=LiteLlm(model=MODEL_GPT_4O,api_key=OPENAI_API_KEY), # LiteLLM model string format
    instruction=DB_MCP_PROMPT,
    tools=[
        MCPToolset(
            connection_params=StdioServerParameters(
                command='python3', # Command to run your MCP server script
                args=[PATH_TO_YOUR_MCP_SERVER_SCRIPT], # Argument is the path to the script
            ),
            tool_filter= None
        )
    ],
)