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
    provider: str = "GPT-4o-mini"  # GPT-4o, Gemini...
    schema_choice: str = display_schema

class GraphQLInput(BaseModel):
    graphql_query: str

# ---------- ENDPOINT 1 : Nala2GraphQL ----------

@app.post("/nala2graphql")
async def nala_to_graphql(request: NalaInput):
    """
    Transforme une requête en langage naturel en une requête GraphQL uniquement.
    """
    # Préparer le prompt pour ne retourner que GraphQL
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
        database_schema=request.schema_choice,
        azure_memory_list=all_distinct_memory_instances,
        azure_vcpu_list=distinct_vcpu_instances,
        azure_region_list=main_regions_code_instance,
        aws_memory_list=aws_all_distinct_memory_instances,
        aws_vcpu_list=aws_distinct_vcpu_instances,
        aws_region_list=aws_main_regions_code_instance,
    )
    
    logger.info(f"Prompt Agent: {prompt_agent}")

    # Choix du modèle
    llm = ChatOpenAI(model=request.provider, openai_api_key=os.environ.get("OPENAI_API_KEY"))
    
    response = await llm.ainvoke(prompt_agent)
    logger.info(f"Response: {response}")

    # On récupère uniquement la requête GraphQL générée
    graphql_text = response.content.strip()
    graphql_queries = [q.strip() for q in graphql_text.split('---') if q.strip()]

    logger.info(f"Responses Graphql: {graphql_queries}")
    
    if not graphql_text:
        return {"graphql_text": "Le modèle n'a pas généré de GraphQL."}

    return {"graphql_query": graphql_text}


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
