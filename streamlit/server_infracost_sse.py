#Server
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
import os
import shutil

from typing import List, Dict
from itertools import product

import aiohttp
import asyncio

import uuid
import glob

logger = logging.getLogger()

INFRACOST_API_KEY = None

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
    logger.debug(f"API key set successfully: {INFRACOST_API_KEY[:3]}...{INFRACOST_API_KEY[-3:]}")
    return JSONResponse({"message": "API key set successfully"})

async def execute_graphql_in_infracost_async(graphql_query: str):
    global INFRACOST_API_KEY
    headers = {
        "X-Api-Key": INFRACOST_API_KEY,
        "Content-Type": "application/json"
    }
    
    redacted_headers = {
        "X-Api-Key": f"{INFRACOST_API_KEY[:3]}...{INFRACOST_API_KEY[-3:]}",
        "Content-Type": "application/json"
    }
    
    url = "https://pricing.api.infracost.io/graphql"
    
    logger.info("Sending an asynchronous GraphQL request to the Infracost API...")
    logger.debug(f"GraphQL request content: {graphql_query}")
    logger.debug(f"Headers used (redacted): {redacted_headers}")

    async with aiohttp.ClientSession() as session:
        async with session.post(url, json={"query": graphql_query}, headers=headers) as resp:
            status = resp.status
            content_type = resp.headers.get("Content-Type", "")
            text = await resp.text()
            if status != 200 or "application/json" not in content_type:
                logger.warning(f"API error {status}: {text[:200]}")  # truncate if the HTML is too long
                return {"error": f"Bad response {status}", "content": text}
            return await resp.json()

def read_and_get_global_cheapest(folder_path: str, ascending: bool = True):
    all_products = []
    # 🔹 Récupère tous les fichiers results_*.json
    json_files = glob.glob("results_*.json", root_dir=folder_path)
    logger.info(f"Scanning {len(json_files)} JSON result files in '{folder_path}'...")

    for file_path in json_files:
        with open(folder_path / file_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    produit = json.loads(line.strip())
                    all_products.append(produit)
                except json.JSONDecodeError:
                    logger.warning(f"Skipping malformed line in {file_path}")
                    continue
        
    produits_tries = sorted(all_products, key=lambda x: x.get("price", float("inf")), reverse=not ascending)
    ordre = "Ascending" if ascending else "Descending"
    logger.info(f"Best prices ({ordre}) — top 20: {str(produits_tries[:20])}")
    return produits_tries

async def batch_execute_graphql_async(graphql_query, folder_path) -> None:
    request_id = str(uuid.uuid4())  # ID unique pour cette requête
    output_file = Path(f"results_{request_id}.json")

    # Création du dossier 'data' s'il n'existe pas
    data_folder = Path(folder_path)
    data_folder.mkdir(parents=True, exist_ok=True)

    logger.info(f"[{request_id}] Executing GraphQL request, output -> {output_file.name}")
    logger.info(f"Calling batch_execute_graphql with the GraphQL request : {graphql_query}")
    logger.debug("Executing the Infracost request...")

    response = await execute_graphql_in_infracost_async(graphql_query)
    if "error" in response:
        logger.error(f"Error executing GraphQL query: {response['error']}")
        return

    logger.info("API response retrieval complete")
    products_by_cloud = {
        "aws": [],
        "azure": [],
        "unknown": []
    }

    for produit in response.get("data", {}).get("products", []):
        cloud = produit.get("vendorName", "unknown").lower()
        region = produit.get("region", "")
        attributes = {attr["key"]: attr["value"] for attr in produit.get("attributes", [])}

        if cloud == "aws":
            memory = attributes.get("memory", "")
            vcpus = attributes.get("vcpu", "")
            instancetype = attributes.get("instanceType", "")
        elif cloud == "azure":
            memory = attributes.get("memoryInGB", "")
            vcpus = attributes.get("vCpusAvailable", "")
            instancetype = attributes.get("skuName", "")
        else:
            memory = attributes.get("memory", "") or attributes.get("memoryInGB", "")
            vcpus = attributes.get("vcpu", "") or attributes.get("vCpusAvailable", "")
            instancetype = attributes.get("instanceType", "") or attributes.get("skuName", "")

        for price in produit.get("prices", []):
            try:
                prix_val = float(price.get("USD", "0"))
                if prix_val <= 0:
                    continue
            except ValueError:
                continue

            po = price.get("purchaseOption", "")
            termlength = price.get("termLength", "")
            item = {
                "price": prix_val,
                "unit": price.get("unit"),
                "region": region,
                "memory": memory,
                "vcpu": vcpus,
                "description": price.get("description", ""),
                "nameInstance": instancetype,
                "purchaseOption": po,
                "termLength": termlength,
                "cloud": cloud
            }
            products_by_cloud.get(cloud, products_by_cloud["unknown"]).append(item)

    # Écriture des résultats dans le dossier 'data'
    output_path = data_folder / output_file
    with open(output_path, "a", encoding="utf-8") as f:
        for cloud, produits in products_by_cloud.items():
            if not produits:
                logger.info(f"No products found for {cloud.upper()}")
                continue
            produits_tries = sorted(produits, key=lambda x: x["price"])[:3]
            logger.info(f"Top {len(produits_tries)} products for {cloud.upper()}:")
            for p in produits_tries:
                logger.info(p)
                f.write(json.dumps(p) + "\n")

    total_saved = sum(len(p) for p in products_by_cloud.values())
    logger.info(f"Total products extracted across all clouds: {total_saved}")
    

# Now, no more json file should be created in the data folder, so this function must be fixed!
def reset_result_file(folder_path: str = "data"):
    if os.path.isdir(folder_path): 
        shutil.rmtree(folder_path)
        logger.info(f"Data folder '{folder_path}' has been removed.")
    else:
        logger.info(f"No data folder '{folder_path}' to remove.")

@server.tool()
async def generate_cartesian_queries(graphql_templates: List[str], param_values: Dict[str, List[str]], ascending: bool = True):
    """
    Generates all GraphQL queries from a list of templates and combinations of parameters (Cartesian product),
    then calls the process_user_query tool to execute them.

    :param graphql_templates: List of GraphQL templates with variables in the form $var.
    :param param_values: Dictionary of parameters with their corresponding lists of values.
    :param ascending: Boolean indicating whether to execute queries in ascending order.
    :return: Results returned by process_user_query.
    """
    logger.info("Starting query generation from templates and parameters...")

    keys = list(param_values.keys())
    combinations = list(product(*param_values.values()))

    logger.info(f"{len(combinations)} combinations generated from the parameters.")

    combination_count = 0
    all_queries = []

    for template in graphql_templates:
        for values in combinations:

            query_instance = template
            param_dict = dict(zip(keys, values))

            for key, val in param_dict.items():
                query_instance = query_instance.replace(f"${key}", f"{val}")

            all_queries.append(query_instance)
            combination_count += 1
    
    logger.info(f"{len(all_queries)} queries ready to be processed.")
    results = await process_user_query_async(all_graphql_queries=all_queries, ascending=ascending)
    return results

sem = asyncio.Semaphore(10)  # max 10 requêtes simultanées
async def limited_batch_execute(query, folder_path: str):
    async with sem:
        return await batch_execute_graphql_async(query, folder_path)

@server.tool()
async def process_user_query_async(all_graphql_queries: list[str], ascending: bool = True):
    logger.info("Starting user query processing with process_user_query")

    query_folder = str(uuid.uuid4()) # unique folder inside data for this tool call
    folder_path = Path("data") / Path(query_folder)

    tasks = [limited_batch_execute(q, folder_path) for q in all_graphql_queries]
    await asyncio.gather(*tasks)  #Runs all queries in parallel

    logger.debug(f"Complete list of GraphQL sub-queries : {all_graphql_queries}")
    logger.debug(f"Sort order selected : {'Ascending' if ascending else 'Descending '}")

    final_results = read_and_get_global_cheapest(folder_path=folder_path, ascending=ascending) 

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
    reset_result_file()
    mcp_server = server._mcp_server
    starlette_app = create_starlette_app(mcp_server, debug=True)
    logger.info("SSE server starting on http://localhost:8001")
    uvicorn.run(starlette_app, host="0.0.0.0", port=8001)