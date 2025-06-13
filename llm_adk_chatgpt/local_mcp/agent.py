from google.adk.models.lite_llm import LiteLlm
from pathlib import Path
import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from local_mcp.utils.custom_adk_patches import CustomMCPToolset as MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioServerParameters
from local_mcp.prompt import DB_MCP_PROMPT

"""
Commande pour lancer la partie client:
cd llm_adk_chatgpt/
adk web --no reload 

Lien de vidéo d'explication sur le test Local MCP Server
https://www.youtube.com/watch?v=HkzOrj2qeXI

Code pour simuler:
https://github.com/bhancockio/adk-mcp-tutorial/tree/main/local_mcp

When hitting the _make_subprocess_transport NotImplementedError, consider using adk web --no-reload instead.

Erreur rencontré lors du test sur Windows
2025-06-11 17:35:21,230 - ERROR - fast_api.py:788 - Error in event_generator: Connection closed
Traceback (most recent call last):
    async for event in runner.run_async(
    async for event in invocation_context.agent.run_async(invocation_context):
    async for event in self._run_async_impl(ctx):
    async for event in self._llm_flow.run_async(ctx):
    async for event in self._run_one_step_async(invocation_context):
    async for event in self._preprocess_async(invocation_context, llm_request):
    for tool in await agent.canonical_tools(
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    resolved_tools.extend(await _convert_tool_union_to_tools(tool_union, ctx))
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    return await tool_union.get_tools(ctx)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    return await func(self, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    self._session = await self._mcp_session_manager.create_session()
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    await session.initialize()
    result = await self.send_request(
             ^^^^^^^^^^^^^^^^^^^^^^^^
    raise McpError(response_or_error.error)
mcp.shared.exceptions.McpError: Connection closed

Solution: Installer WSL
et utiliser la version Python 3.12.3
et puis créer votre environnement avec les packages installés dans requirements.txt

"""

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