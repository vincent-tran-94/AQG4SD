# api_main.py
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging
from agent import aws_all_distinct_memory_instances, aws_distinct_vcpu_instances, aws_main_regions_code_instance, all_distinct_memory_instances, distinct_vcpu_instances, main_regions_code_instance
from langchain.prompts import PromptTemplate
from templates_infracost import prompt_only_generate_graphql
from schema_infracost import display_schema
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from typing import List
import os
from mcp import ClientSession
from mcp.client.sse import sse_client
import requests
import json

load_dotenv()

logger = logging.getLogger("api")

app = FastAPI(
    title="Infracost API Gateway",
    description="Expose endpoints for Nala2GraphQL, MCP computations, GraphQL2Nala, and the full pipeline.",
    version="1.0.0"
)

# ---------- MODELS ----------

class NalaInput(BaseModel):
    prompt: str
    provider: str
    schema_choice: str 

class GraphQLInput(BaseModel):
    graphql_queries: List[str]


# ---------- ENDPOINT 1 : Nala2GraphQL ----------
@app.post("/nala2graphql")
async def nala_to_graphql(request: NalaInput):
    """
    Transforme une requête en langage naturel en une ou plusieurs requêtes GraphQL.
    Génère toutes les combinaisons vCPU/mémoire si des plages sont fournies.
    """
    list_aws_purchase_option = ["on_demand", "reserved","spot"]
    list_azure_purchase_option =  ["Consumption","Reservation","Spot"]
    # Préparer le prompt
    prompt_agent = PromptTemplate(
        template=prompt_only_generate_graphql,
        input_variables=[
            "database_schema",
            "azure_memory_list",
            "azure_vcpu_list",
            "azure_region_list",
            "aws_memory_list",
            "aws_vcpu_list",
            "aws_region_list",
        ],
        template_format="jinja2"
    ).format(
        user_prompt=request.prompt,
        database_schema=request.schema_choice,
        azure_memory_list=all_distinct_memory_instances,
        azure_vcpu_list=distinct_vcpu_instances,
        azure_region_list=main_regions_code_instance,
        aws_memory_list=aws_all_distinct_memory_instances,
        aws_vcpu_list=aws_distinct_vcpu_instances,
        aws_region_list=aws_main_regions_code_instance,
        list_aws_purchase_option=list_aws_purchase_option,
        list_azure_purchase_option=list_azure_purchase_option
    )
    
    logger.info(f"Prompt Agent: {prompt_agent}")

    # Appel du modèle
    llm = ChatOpenAI(model=request.provider, openai_api_key=os.environ.get("OPENAI_API_KEY"))
    response = await llm.ainvoke(prompt_agent)    
    #logger.info(f"Response from LLM: {response.content}")
    # response.content est le texte brut du LLM
    llm_text = response.content.strip()
    llm_text  = llm_text.replace("```json", "").replace("```", "").strip()
    logger.info(f"Response Graphql: {llm_text}")

    return {"graphql_queries": llm_text}

# ---------- ENDPOINT 2 : MCP Executor ----------
MCP_SERVER_URL = "http://localhost:8001/sse"

@app.post("/run_mcp_computation")
async def run_mcp_computation(graphql_input: GraphQLInput):
    """
    Appelle l'outil 'process_user_query_async' du serveur MCP via SSE.
    """
    # Envoi de la clé API au serveur (HTTP POST classique)
    api_key = os.environ.get("INFRACOST_API_KEY")
    requests.post("http://localhost:8001/set_api_key", json={"api_key": api_key})

    # Connexion SSE
    async with sse_client(url=MCP_SERVER_URL) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            logger.info("Connecté au serveur MCP (SSE)")

            # 3Appel du tool process_user_query_async
            graphql_queries = graphql_input.graphql_queries  # suppose que c’est une liste
            params = {"all_graphql_queries": graphql_queries, "ascending": True}

            logger.info(f"Appel de l'outil process_user_query_async avec {len(graphql_queries)} requêtes...")
            get_final_response = await session.call_tool("process_user_query_async", params)

            logger.info("Réponse du serveur MCP reçue")
            return get_final_response

@app.post("/run_all_process")
async def run_all_process(request: NalaInput):
    logger.info(f"Processing run all process")
    all_graphql = await nala_to_graphql(request)
    
    logger.info(f"all_graphql: {all_graphql}")
    raw_graphql_queries = all_graphql['graphql_queries']
    graphql_list = json.loads(raw_graphql_queries)
    payload = {"graphql_queries": graphql_list}
    graphql_input = GraphQLInput(**payload)  

    finals_results = await run_mcp_computation(graphql_input)
    logger.info(f"finals_results: {finals_results}")
    
    return {"list_graphql:": all_graphql, "final_results:": finals_results}


# ---------- ENDPOINT 3 : GraphQL2Nala ----------

@app.post("/graphql2nala")
async def graphql_to_nala(request: GraphQLInput):
    """
    Traduit une requête GraphQL vers une explication en langage naturel.
    """
    # Simple conversion via LLM (tu peux utiliser GPT-4o ou Gemini)
    from langchain_openai import ChatOpenAI
    from langchain.prompts import PromptTemplate

    try:
        llm = ChatOpenAI(model="gpt-4o-mini")
        template = PromptTemplate.from_template("""
        Traduis la requête GraphQL suivante en une phrase naturelle en français, claire et concise :
        ```graphql
        {query}
        ```
        """)
        prompt = template.format(query=request.graphql_query)
        response = await llm.ainvoke(prompt)
        return {"nala_description": response.content}
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail=str(e))


# ---------- RUN SERVER ----------

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8082)
