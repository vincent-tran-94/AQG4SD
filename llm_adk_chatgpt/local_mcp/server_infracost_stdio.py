# File server.py

import requests
import os
from dotenv import load_dotenv

import logging  # Added logging

import mcp.server.stdio  # For running as a stdio server
from google.adk.tools.function_tool import FunctionTool
from google.adk.tools.mcp_tool.conversion_utils import adk_to_mcp_tool_type

from mcp import types as mcp_types  # Use alias to avoid conflict
from mcp.server.lowlevel import NotificationOptions, Server
from mcp.server.models import InitializationOptions
import asyncio

import json


load_dotenv()

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    filename="mcp_server_activity.log",  # fichier de logs
    filemode='w'  # mode 'a' pour append (ajouter), 'w' pour écraser à chaque démarrage
)

logger = logging.getLogger(__name__)
# Create an MCP server instance with an identifier ("Infracost Cloud Pricing")

def execute_graphql_in_infracost(graphql_query):
    INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")
    authorization_token=INFRACOST_API_KEY

    headers={"X-Api-Key":authorization_token,
             "Content-Type": "application/json"}
    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": graphql_query},
        headers=headers
    )
    if response.status_code != 200:
        return f"Erreur {response.status_code}: {response.text}"

    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        logger.info("JSON Decode Error:", e)
        return {"error": "Response is not JSON", "content": response.text}

    

def batch_execute_graphql(graphql_query) -> list:
    produits_extraits = []
    response = execute_graphql_in_infracost(graphql_query)
    for produit in response["data"]["products"]:
        region = produit.get("region", "")
        instance_type = ""
        memory = ""
        operating_system = ""
        storage = ""
    
        # Extraction des attributs
        for attr in produit.get("attributes", []):
            if attr["key"] == "instanceType":
                instance_type = attr["value"]
            elif attr["key"] == "memory":
                memory = attr["value"]
            elif attr["key"] == "operatingSystem":
                operating_system = attr["value"]
            elif attr["key"] == "storage":
                storage = attr["value"]
    
        # Extraction des prix
        for price in produit.get("prices", []):
            try:
                prix_val = float(price.get("USD", "0"))
            except ValueError:
                continue
            
            if prix_val > 0 and price.get("unit") == "Hrs":
                produits_extraits.append({
                    "prix": prix_val,
                    "unit": price.get("unit"),
                    "region": region,
                    "description": price.get("description", ""),
                    "instance_type": instance_type,
                    "memory": memory,
                    "os": operating_system,
                    "storage": storage
                })

    #Prix le moins cher
    lower_price = sorted(produits_extraits, key=lambda x: x["prix"])

    #Prendre le meilleur produit pour chaque requête
    best_products = lower_price[:3]
    return best_products

adk_tool_to_expose = FunctionTool(func=batch_execute_graphql)

app = Server("Infracost Cloud Pricing")


@app.list_tools()
async def list_mcp_tools() -> list[mcp_types.Tool]:
    """MCP handler to list tools this server exposes."""
    logging.info("MCP Server: Received list_tools request.")  # Changed print to logging.info
    mcp_tool_schema = adk_to_mcp_tool_type(adk_tool_to_expose)
    logging.info(f"MCP Server: Advertising tool: {mcp_tool_schema.name}")
    return [mcp_tool_schema]


@app.call_tool()
async def call_mcp_tool(
    name: str, arguments: dict
) -> list[mcp_types.Content]: # MCP uses mcp_types.Content
    """MCP handler to execute a tool call requested by an MCP client."""
    logging.info(f"MCP Server: Received call_tool request for '{name}' with args: {arguments}")

    # Check if the requested tool name matches our wrapped ADK tool
    if name == adk_tool_to_expose.name:
        try:
            # Execute the ADK tool's run_async method.
            # Note: tool_context is None here because this MCP server is
            # running the ADK tool outside of a full ADK Runner invocation.
            # If the ADK tool requires ToolContext features (like state or auth),
            # this direct invocation might need more sophisticated handling.
            adk_tool_response = await adk_tool_to_expose.run_async(
                args=arguments,
                tool_context=None,
            )
            logging.info(f"MCP Server: ADK tool '{name}' executed. Response: {adk_tool_response}")

            # Format the ADK tool's response (often a dict) into an MCP-compliant format.
            # Here, we serialize the response dictionary as a JSON string within TextContent.
            # Adjust formatting based on the ADK tool's output and client needs.
            response_text = json.dumps(adk_tool_response, indent=2)
            # MCP expects a list of mcp_types.Content parts
            return [mcp_types.TextContent(type="text", text=response_text)]

        except Exception as e:
            logging.info(f"MCP Server: Error executing ADK tool '{name}': {e}")
            # Return an error message in MCP format
            error_text = json.dumps({"error": f"Failed to execute tool '{name}': {str(e)}"})
            return [mcp_types.TextContent(type="text", text=error_text)]
    else:
        # Handle calls to unknown tools
        logging.info(f"MCP Server: Tool '{name}' not found/exposed by this server.")
        error_text = json.dumps({"error": f"Tool '{name}' not implemented by this server."})
        return [mcp_types.TextContent(type="text", text=error_text)]


async def run_mcp_stdio_server():
    """Runs the MCP server, listening for connections over standard input/output."""
    # Use the stdio_server context manager from the mcp.server.stdio library
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        logging.info("MCP Stdio Server: Starting handshake with client...")
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name=app.name, # Use the server name defined above
                server_version="0.1.0",
                capabilities=app.get_capabilities(
                    # Define server capabilities - consult MCP docs for options
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )
        print("MCP Stdio Server: Run loop finished or client disconnected.")

if __name__ == "__main__":
    print("Launching MCP Server to expose ADK tools via stdio...")
    try:
        asyncio.run(run_mcp_stdio_server())
    except KeyboardInterrupt:
        print("\nMCP Server (stdio) stopped by user.")
    except Exception as e:
        print(f"MCP Server (stdio) encountered an error: {e}")
    finally:
        print("MCP Server (stdio) process exiting.")