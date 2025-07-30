#Server
import requests
from dotenv import load_dotenv
import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route, Mount
from starlette.responses import Response, JSONResponse
from mcp.server.fastmcp import FastMCP
from mcp.server import Server
from mcp.server.sse import SseServerTransport
import logging
import json
from pathlib import Path
import sys
from log_color import ColorFormatter
import argparse
import logging

from typing import List, Dict
from itertools import product

logger = logging.getLogger()

load_dotenv()

INFRACOST_API_KEY = None
NAME_OUTPUT_FILE = "results_output_request_infracost.json"
OUTPUT_FILE = Path(NAME_OUTPUT_FILE)

def parse_args():
    parser = argparse.ArgumentParser(description="Start the Infracost SSE server with log level.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--debug", action="store_true", help="Enable DEBUG logging")
    group.add_argument("--info", action="store_true", help="Enable INFO logging (default)")
    return parser.parse_args()

def configure_terminal_logger():
    global logger
    #logger = logging.getLogger()
    logger.setLevel(logging.INFO) 
    logger.handlers.clear()
    console_handler = logging.StreamHandler(sys.stdout)
    formatter = ColorFormatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

server = FastMCP("Infracost Cloud Pricing")

# Endpoint to receive and store the INFRACOST API key from STREAMLIT TO SERVER via POST JSON
async def set_api_key(request: Request):
    global INFRACOST_API_KEY
    data = await request.json()
    INFRACOST_API_KEY = data.get("api_key")
    logger.debug(f"API key set successfully: {INFRACOST_API_KEY}")
    return JSONResponse({"message": "API key set successfully"})


def execute_graphql_in_infracost(graphql_query):
    global INFRACOST_API_KEY
    headers={"X-Api-Key":INFRACOST_API_KEY,
             "Content-Type": "application/json"}
    
    logger.info("Sending GraphQL request to Infracost API...")
    logger.debug(f"GraphQL request content : {graphql_query}")
    logger.debug(f"Headers used : {headers}")

    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": graphql_query},
        headers=headers
    )
    logger.info(f"Response status: {response.status_code}")

    if response.status_code != 200:
        logger.warning(f"API error {response.status_code}: {response.text}")
    try:
        response_json = response.json() 
        return response_json
    except requests.exceptions.JSONDecodeError as e:
        logger.error(f"JSON decoding error : {e}")
        return {"error": "Response is not JSON", "content": response.text}

def read_and_get_global_cheapest(file_path=NAME_OUTPUT_FILE, ascending: bool = True):
    all_products = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                produit = json.loads(line.strip())
                all_products.append(produit)
            except json.JSONDecodeError:
                continue

    produits_tries = sorted(all_products, key=lambda x: x["price"], reverse=not ascending)
    ordre = "Ascending" if ascending else "Descending"
    logger.info(f"Best prices {ordre} : {str(produits_tries[:10])}")

    return produits_tries

def batch_execute_graphql(graphql_query) -> None:
    
    logger.info(f"Calling batch_execute_graphql with the GraphQL request : {graphql_query}")
    logger.debug("Executing the Infracost request...")

    prices_and_products_extraits = []
    response = execute_graphql_in_infracost(graphql_query)
    #logger.debug(f"Full API response: {response}") #Only to check full API details/to see the content
    logger.info(f"API response retrieval complete")

    #print(response) #to see the content

    for produit in response["data"]["products"]:
        region = produit.get("region", "")
        instance_type = ""
        memory = ""
        operating_system = ""
        storage = ""
        vcpu = ""

        for attr in produit.get("attributes", []):
            if attr["key"] == "instanceType":
                instance_type = attr["value"]
            elif attr["key"] == "memory":
                memory = attr["value"]
            elif attr["key"] == "vcpu":
                vcpu = attr["value"]
            elif attr["key"] == "operatingSystem":
                operating_system = attr["value"]
            elif attr["key"] == "storage":
                storage = attr["value"]

        for price in produit.get("prices", []):
            try:
                prix_val = float(price.get("USD", "0"))
            except ValueError:
                continue

            if prix_val > 0 and price.get("unit") == "Hrs":
                prices_and_products_extraits.append({
                    "price": prix_val,
                    "unit": price.get("unit"),
                    "region": region,
                    "description": price.get("description", ""),
                    "instance_type": instance_type,
                    "memory": memory,
                    "vcpu":vcpu,
                    "os": operating_system,
                    "storage": storage
                })

    lower_price = sorted(prices_and_products_extraits, key=lambda x: x["price"])
    best_products = lower_price[:3] 

    seen = set()  
    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        for produit in best_products:
            ligne_json = json.dumps(produit)
            if ligne_json not in seen:
                f.write(ligne_json + "\n")
                seen.add(ligne_json)
    logger.info(f"Top products extracted : {str(best_products[:10])}")

def reset_result_file(file_path=NAME_OUTPUT_FILE):
    Path(file_path).write_text("")
    logger.info("Results file reset.")


@server.tool()
def generate_cartesian_queries(graphql_templates: List[str], param_values: Dict[str, List[str]], ascending: bool = True):
    """
    Generates all GraphQL queries from a list of templates and combinations of parameters (Cartesian product),
    then calls the process_user_query tool to execute them.

    :param graphql_templates: List of GraphQL templates with variables in the form $var.
    :param param_values: Dictionary of parameters with their corresponding lists of values.
    :param ascending: Boolean indicating whether to execute queries in ascending order.
    :return: Results returned by process_user_query.
    """
    #reset_result_file() 
    max_combinations = 60  # Safety limit to avoid too many executions
    logger.info("Starting query generation from templates and parameters...")

    keys = list(param_values.keys())
    combinations = list(product(*param_values.values()))

    logger.info(f"{len(combinations)} combinations generated from the parameters.")

    # Global limit on all generated combinations (across all templates)
    total_limit = min(max_combinations, len(combinations) * len(graphql_templates))
    combination_count = 0

    all_queries = []

    for template in graphql_templates:
        for values in combinations:
            if combination_count >= total_limit:
                break

            query_instance = template
            param_dict = dict(zip(keys, values))

            for key, val in param_dict.items():
                query_instance = query_instance.replace(f"${key}", f"{val}")

            all_queries.append(query_instance)
            combination_count += 1

        if combination_count >= total_limit:
            logger.info(f"Limited to {total_limit} generated queries.")
            break
    
    logger.info(f"{len(all_queries)} queries ready to be processed.")
    results = process_user_query(all_graphql_queries=all_queries, ascending=ascending)
    return results

#@server.tool()
def process_user_query(all_graphql_queries: list[str], ascending: bool = True):
    
    logger.info("Starting user query processing with process_user_query")

    for gql_query in all_graphql_queries: 
        batch_execute_graphql(gql_query)

    logger.debug(f"Complete list of GraphQL sub-queries : {all_graphql_queries}")
    logger.debug(f"Sort order selected : {'Ascending' if ascending else 'Descending '}")

    final_results = read_and_get_global_cheapest(ascending=ascending) 

    return final_results 

def create_starlette_app(mcp_server: Server, *, debug: bool = False) -> Starlette:
    """Create a Starlette application that can serve the MCP server with SSE."""
    sse = SseServerTransport("/messages/")
    async def handle_sse(request: Request):
        async with sse.connect_sse(
            request.scope,
            request.receive,
            request._send,
        ) as (read_stream, write_stream):
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options(),
            )
        return Response("SSE connection closed", status_code=200) 

    return Starlette(
        debug=debug,
        routes=[
            Route("/sse", endpoint=handle_sse),
            Route("/set_api_key", set_api_key, methods=["POST"]),
            Mount("/messages/", app=sse.handle_post_message),
        ],
    )

if __name__ == "__main__":    
    args = parse_args()
    log_level = logging.DEBUG if args.debug else logging.INFO   
    configure_terminal_logger()
    logger = logging.getLogger()
    logger.setLevel(log_level) 
    for name in ["uvicorn", "uvicorn.error", "uvicorn.access"]:
        logging.getLogger(name).setLevel(log_level)

    logger.info(f"Log level set to {'DEBUG' if log_level == logging.DEBUG else 'INFO'}")
    mcp_server = server._mcp_server
    starlette_app = create_starlette_app(mcp_server, debug=True)
    logger.info("SSE server starting on http://localhost:8001")
    uvicorn.run(starlette_app, host="0.0.0.0", port=8001)