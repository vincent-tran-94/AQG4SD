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
from typing import List, Dict
from itertools import product
import os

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
    graphql_query: str

def generate_cartesian_queries_graphql(graphql_templates: List[str], param_values: Dict[str, List[str]]):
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

    return all_queries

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
    logger.info(f"Response from LLM: {response.content}")
    # response.content est le texte brut du LLM
    llm_text = response.content.strip()

    return {"graphql_queries": llm_text}

# ---------- ENDPOINT 2 : MCP Executor ----------

@app.post("/mcp")
async def run_mcp_computation(graphql_input: GraphQLInput):
    """
    Exécute le serveur MCP sur une requête GraphQL.
    """
    from server_infracost_sse import execute_graphql_in_infracost_async

    try:
        results = await execute_graphql_in_infracost_async(graphql_input.graphql_query)
        if isinstance(results, dict):
            for k in results.keys():
                if k is None:
                    raise ValueError("Found None key in results")
        return {"results": results}
    except Exception as e:
        logger.error(e)
        raise HTTPException(status_code=500, detail=str(e))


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
