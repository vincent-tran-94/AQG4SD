# api_main.py
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
import logging
from agent import aws_all_distinct_memory_instances, aws_distinct_vcpu_instances, aws_main_regions_code_instance, all_distinct_memory_instances, distinct_vcpu_instances, main_regions_code_instance
from langchain.prompts import PromptTemplate
from templates_infracost import prompt_only_generate_graphql, prompt_parsing_results
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from typing import List, Optional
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
#Classe qui permet de définir les entrées du besoin utilisateur selon le choix du modèle LLM
class NalaInput(BaseModel):
    prompt: str
    provider: str
    schema_choice: str 

#Classe qui prépare l'injection des requêtes graphQL
class GraphQLInput(BaseModel):
    graphql_queries: List[str]

#Classe qui permet de récupérer tout les résultats finaux dans le MCP
class PricingResult(BaseModel):
    price: float
    unit: str
    region: str
    memory: str
    vcpu: str
    description: Optional[str]
    nameInstance: Optional[str]
    purchaseOption: Optional[str]
    termLength: Optional[str]
    cloud: str

#Classe qui permet d'obtenir les réponses en sortie
class ResultsOutput(BaseModel):
    prompt: str
    provider : str
    results_pricing: List[PricingResult]

    @classmethod
    def from_input(cls, nalainput: NalaInput, results_pricing: List[PricingResult]):
        """Construit ResultsOutput à partir de NalaInput"""
        return cls(
            prompt=nalainput.prompt,
            provider=nalainput.provider,
            results_pricing=results_pricing
        )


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
    if request.provider in ["gpt-4o","gpt-4o-mini"]:
        llm = ChatOpenAI(model=request.provider, openai_api_key=os.environ.get("OPENAI_API_KEY"))

    elif request.provider in ["meta/llama-3.1-70b-instruct"]: 
        llm = ChatOpenAI(openai_api_key=os.environ.get("NVIDIA_API_KEY"),
                        base_url="https://integrate.api.nvidia.com/v1",
                        model=request.provider,
                        temperature=0
                        )
        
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
            get_final_response_content = get_final_response.content
            list_final_response = []
            for element in get_final_response_content:
                parsed = json.loads(element.text)
                list_final_response.append(parsed)

            logger.info(f"List_final_response {list_final_response}")
            logger.info("Réponse du serveur MCP reçue")
            return list_final_response


# ---------- ENDPOINT 3 : final response purchase ----------
@app.post("/final_response_purchase")
async def final_response_purchase(payload: ResultsOutput):
    """
    Interprête les résultats de tarifications les moins chers 
    en définissant un autre agent pour observer ce qui peut correspond les résultats en sortie
    """
    prompt_agent = PromptTemplate(
    template=prompt_parsing_results,
    input_variables=[
        "user_prompt",
        "all_purchases"
    ],
    template_format="jinja2"
    ).format(
        user_prompt=payload.prompt,
        all_purchases=payload.results_pricing,
    )

    if payload.provider in ["gpt-4o","gpt-4o-mini"]:
        llm = ChatOpenAI(model=payload.provider, openai_api_key=os.environ.get("OPENAI_API_KEY"))
    
    elif payload.provider in ["meta/llama-3.1-70b-instruct"]: 
        llm = ChatOpenAI(openai_api_key=os.environ.get("NVIDIA_API_KEY"),
                        base_url="https://integrate.api.nvidia.com/v1",
                        model=payload.provider,
                        temperature=0
                        )

    response = await llm.ainvoke(prompt_agent)
    logger.info(f"Response finale: {response.content}")
    return {"final_response": response.content}

# ---------- ENDPOINT 4 : run all process  ----------
@app.post("/run_all_process")
async def run_all_process(request: NalaInput):
    logger.info(f"Processing run all process")
    all_graphql = await nala_to_graphql(request)
    
    logger.info(f"all_graphql: {all_graphql}")
    raw_graphql_queries = all_graphql['graphql_queries']
    graphql_list = json.loads(raw_graphql_queries)
    payload = {"graphql_queries": graphql_list}
    graphql_input = GraphQLInput(**payload)  

    get_results_pricing = await run_mcp_computation(graphql_input)
    logger.info(f"get_results_pricing: {get_results_pricing}")
    payload_2 = ResultsOutput.from_input(request, get_results_pricing)
    get_final_reponse = await final_response_purchase(payload_2)
    logger.info(f"get_final_reponse: {get_final_reponse}")
    logger.info(f"Sucessful all responses")
    return {"list_graphql": all_graphql, "results_pricing": get_results_pricing,"final_response": get_final_reponse }


# ---------- RUN SERVER ----------

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8082)
