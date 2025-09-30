import pytest
import os
import time
from dotenv import load_dotenv
from langsmith import testing as t
from mcp.client.sse import sse_client
from mcp import ClientSession
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain.prompts import PromptTemplate
from langchain_core.messages import AIMessage, HumanMessage
from streamlit.templates_infracost import prompt_template_agent
from streamlit.schema_infracost import display_schema
from streamlit.old_schema_infracost import get_schema
from langgraph.prebuilt import create_react_agent
from streamlit.server_infracost_sse import reset_result_file
from langchain_openai import ChatOpenAI
import requests
from collections import Counter
from langchain.callbacks.base import BaseCallbackHandler
from typing import Any, Dict, List
from langchain_core.outputs import LLMResult
from streamlit.server_infracost_sse import reset_result_file

class TokenLoggerCallback(BaseCallbackHandler):
    """
    Callback pour enregistrer les métriques de tokens, de coût et de temps d'exécution pour chaque appel de LLM.
    """
    def __init__(self):
        self.calls = []
        self.start_times = {}

    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs: Any) -> Any:
        run_id = kwargs.get("run_id")
        if run_id:
            self.start_times[run_id] = time.time()

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> Any:
        run_id = kwargs.get("run_id")
        duration = None
        if run_id and run_id in self.start_times:
            duration = time.time() - self.start_times[run_id]
            del self.start_times[run_id]
            
        token_usage = response.llm_output.get("token_usage", {})
        model_name = response.llm_output.get("model_name", "unknown_model")
        
        prompt_tokens = token_usage.get("prompt_tokens", 0)
        completion_tokens = token_usage.get("completion_tokens", 0)
        total_tokens = token_usage.get("total_tokens", 0)
        
        self.calls.append({
            "model_name": model_name,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "completion_time_sec": round(duration,2)
        })

load_dotenv()

print("LangSmith API Key loaded?", bool(os.environ.get("LANGSMITH_API_KEY")))
print("Project:", os.environ.get("LANGCHAIN_PROJECT"))
print("Endpoint:", os.environ.get("LANGSMITH_ENDPOINT"))

prompts = [
    "Get AWS instances in Singapore with Linux that have 1 vCPU and memory have 3.75 GiB RAM.",
    "Get AWS instances available in London with Linux OS, where vCPUs are between 1 and 2, and memory is between 2 GiB and 4 GiB.",
    "Show me AWS and Azure instances between 2 and 4 CPUs and between 2 and 4 GiB RAM in Tokyo",
    "Retrieve all t3.small instances from AWS provider in Canada.",
    "Compare Linux instance AWS plans with 1 VCPU/3.75 GB RAM between Oregon and Tokyo region.",
    "Show me the Azure VMs available in Paris with between 2 and 4 CPUs and between 8 and 16 GB of RAM, on Linux.",
    "Show for Azure and AWS virtual machines with 2, 4, or 8 vCPUs and 8–16 GiB of RAM in Tokyo.",
    "Show me AWS and Azure instances in London with 2 vCPUs and 8 GiB of RAM.",
    "Display Azure reserved instances in Tokyo with 2-4 vCPUs and 8-16 GiB of RAM with a termLength of 3 years.",
    "Find AWS spot and reserved instances in London with 2-8 vCPUs and 8-16 GiB RAM.",
    "Display AWS and Azure spot or reserved instances in Tokyo with 2-4 vCPUs and 8-16 GiB of RAM.",
]

expected_tool_calls = [
    ["process_user_query_async"], #AWS = 1 call 
    ["generate_cartesian_queries"], #AWS = 1 call 
    ["generate_cartesian_queries","generate_cartesian_queries"],  #AWS + Azure = 2 calls tools
    ["process_user_query_async"], #AWS = 1 call 
    ["process_user_query_async"],  #AWS = 1 call
    ["generate_cartesian_queries"],  #Azure = 1 call 
    ["generate_cartesian_queries","generate_cartesian_queries"],  #AWS + Azure = 2 calls tools
    ["process_user_query_async","process_user_query_async"],  #AWS + Azure = 2 calls tools
    ["generate_cartesian_queries"], #Azure = 1 call tool
    ["generate_cartesian_queries"],  #AWS = 1 calls tools 
    ["generate_cartesian_queries","generate_cartesian_queries"], #AWS + Azure = 2 calls tools
]

aws_all_distinct_memory_instances = ['0.5 GiB', '1 GiB', '2 GiB', '3.75 GiB', '4 GiB', '5.25 GiB', '6 GiB', '7 GiB', '7.5 GiB', '8 GiB', '10.5 GiB', '12 GiB', '15 GiB', '15.25 GiB', '16 GiB', '21 GiB', '24 GiB', '30.5 GiB', '30 GiB', '32 GiB', '34.2 GiB', '42 GiB', '48 GiB', '60 GiB', '61 GiB', '64 GiB', '72 GiB', '96 GiB', '122 GiB', '128 GiB', '144 GiB', '160 GiB', '192 GiB', '244 GiB', '256 GiB', '384 GiB', '488 GiB', '512 GiB', '576 GiB', '732 GiB', '768 GiB', '976 GiB', '1024 GiB', '1152 GiB', '1536 GiB', '1952 GiB', '2048 GiB', '3072 GiB', '3904 GiB', '4096 GiB', '6144 GiB', '8192 GiB', '9216 GiB', '12288 GiB', '16384 GiB', '18432 GiB', '24576 GiB', '32768 GiB'] 
aws_distinct_vcpu_instances = ['1', '2', '4', '8', '12', '16', '20', '24', '32', '36', '40', '48', '64', '72', '96', '128', '192', '224', '448', '896']
aws_main_regions_code_instance = ['eu-south-2', 'il-central-1', 'us-west-1', 'us-iso-east-1', 'me-south-1', 'ap-southeast-3', 'sa-east-1', 'us-gov-west-1', 'ap-southeast-4', 'ap-northeast-2', 'ap-northeast-3', 'eu-west-3', 'us-east-2', 'ap-southeast-1', 'ap-south-1', 'af-south-1', 'eu-north-1', 'eu-south-1', 'eu-central-1', 'mx-central-1', 'us-gov-east-1', 'eu-central-2', 'ap-southeast-5', 'eu-west-2', 'ap-southeast-2', 'ca-west-1', 'us-west-2', 'ap-northeast-1', 'ap-east-1', 'ap-south-2', 'us-east-1', 'me-central-1', 'eu-west-1', 'ca-central-1', 'ap-southeast-4', 'ap-southeast-5', 'cn-north-1'] 

all_distinct_memory_instances = ['448', '160', '256', '16', '84', '7', '168', '640', '112', '336', '2', '32', '3892', '512', '28', '1800', '456', '875', '252', '504', '11400', '5700', '768', '208', '974', '1008', '14', '96', '1850', '437.5', '0.75', '110', '0.5', '384', '192', '2794', '4', '1024', '432', '1344', '56', '64', '2048', '128', '672', '8', '224', '3.5', '1792', '1']
distinct_vcpu_instances = ['20', '120', '12', '16', '832', '112', '176', '2', '6', '32', '80', '416', '48', '24', '96', '4', '104', '64', '128', '8', '1']
main_regions_code_instance = ['sgxsingapore1', 'eastus2', 'swedensouth', 'switzerlandnorth', 'jioindiacentral', 'uknorth', 'westcentralus', 'koreacentral', 'qatarcentral', 'malaysiawest', 'japanwest', 'koreasouth', 'centralindia', 'francesouth', 'germanynorth', 'mexicocentral', 'australiaeast', 'attnewyork1', 'southafricawest', 'usgoviowa', 'usgovarizona', 'northeurope', 'indonesiacentral', 'germanywestcentral', 'italynorth', 'newzealandnorth', 'bleufrancesouth', 'switzerlandwest', 'bleufrancecentral', 'centralus', 'austriaeast', 'westus2', 'westeurope', 'southindia', 'israelcentral', 'canadacentral', 'southcentralus', 'japaneast', 'southeastasia', 'australiacentral2', 'australiasoutheast', 'francecentral', 'southafricanorth', 'attdallas1', 'uksouth', 'eastasia', 'westindia', 'jioindiawest', 'uaenorth', 'northcentralus', 'australiacentral', 'westus3', 'eastus2euap', 'taiwannorthwest', 'canadaeast', 'norwayeast', 'brazilsoutheast', 'attdetroit1', 'ukwest', 'attatlanta1', 'uaecentral', 'polandcentral', 'usgovvirginia', 'eastus', 'swedencentral', 'brazilsouth', 'chilecentral', 'norwaywest', 'spaincentral', 'israelnorthwest', 'westus'] 

def compute_metrics(y_true_list, y_pred_list):
    """Calcule précision, rappel et F1 en tenant compte des MULTIPLICITÉS"""
    y_true_counter = Counter(y_true_list)
    y_pred_counter = Counter(y_pred_list)
    tp = sum((y_true_counter & y_pred_counter).values())
    fp = sum((y_pred_counter - y_true_counter).values())
    fn = sum((y_true_counter - y_pred_counter).values())
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    return precision, recall, f1, tp, fp, fn

@pytest.mark.asyncio
@pytest.mark.langsmith
@pytest.mark.parametrize(
    "prompt, expected_tools",
    list(zip(prompts, expected_tool_calls))
)
async def test_agent_tool_calls(prompt, expected_tools):
    """Vérifie que l'agent appelle le bon outil pour chaque prompt utilisateur."""
    start_time_total = time.time()
    server_url = "http://localhost:8001/sse"
    requests.post("http://localhost:8001/set_api_key", json={"api_key": os.environ.get("INFRACOST_API_KEY")}) 

    start_mcp_request = time.time()

    async with sse_client(url=server_url) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            print("\n=== Traitement des requêtes en cours ===")
            tools = await load_mcp_tools(session)
            #print("Tools chargés :", [tool.name for tool in tools])
            #old_schema = get_schema()
            prompt_agent = PromptTemplate(
                template=prompt_template_agent,
                input_variables=["database_schema", "azure_memory_list", "azure_vcpu_list", "azure_region_list", "aws_memory_list", "aws_vcpu_list", "aws_region_list"],
                template_format="jinja2"
            ).format(
                database_schema=display_schema, #Ancien schema or new schema
                azure_memory_list=all_distinct_memory_instances,
                azure_vcpu_list=distinct_vcpu_instances,
                azure_region_list=main_regions_code_instance,
                aws_memory_list=aws_all_distinct_memory_instances,
                aws_vcpu_list=aws_distinct_vcpu_instances,
                aws_region_list=aws_main_regions_code_instance,
            )

            #Changer le nom du modèle sur notre fichier .env qui correspond au nom du projet de Langsmith
            llm = ChatOpenAI(model_name=os.environ.get("NAME_MODEL_LLM"), temperature=0) 
            agent = create_react_agent(llm, tools=tools, prompt=prompt_agent)
            
            token_logger = TokenLoggerCallback()

            NAME_OUTPUT_FILE = "results_output_request_infracost.json"
            reset_result_file(NAME_OUTPUT_FILE)
            result_tools = []
            
            try: 
                agent_input = {
                    "messages": HumanMessage(content=prompt),
                    "database_schema": display_schema, #Ancien schema or new schema
                    "azure_memory_list":all_distinct_memory_instances,
                    "azure_vcpu_list":distinct_vcpu_instances,
                    "azure_region_list":main_regions_code_instance,
                    "aws_memory_list":aws_all_distinct_memory_instances,
                    "aws_vcpu_list":aws_distinct_vcpu_instances,
                    "aws_region_list":aws_main_regions_code_instance,
                }
                
                result = await agent.ainvoke(agent_input, {"callbacks": [token_logger]})
                
                conversation_history = result["messages"]
                for message in conversation_history:
                    if isinstance(message, AIMessage):
                        if message.tool_calls:
                            print("VALIDATION CALL TOOL")
                            for tool_call in message.tool_calls:
                                result_tools.append(tool_call["name"])

            except Exception as e:
                print(f"Error execution Agent: {e}")
                result_tools = []
            
            end_mcp_request = time.time()
            mcp_request_duration_sec = end_mcp_request - start_mcp_request
            
            end_time_total = time.time()
            total_execution_time_sec = end_time_total - start_time_total

            precision, recall, f1, tp, fp, fn = compute_metrics(expected_tools, result_tools)

            print(f"Résultat attendu: {expected_tools}, obtenu: {result_tools}")
            print(f"Metrics for prompt: {prompt}")
            print(f"Precision={precision:.2f}, Recall={recall:.2f}, F1={f1:.2f}")
            print(f"TP={tp}, FP={fp}, FN={fn}")
            print(f"Total execution time (sec): {total_execution_time_sec:.2f}")
            print(f"MCP request duration (sec): {mcp_request_duration_sec:.2f}")

            for i, call in enumerate(token_logger.calls):
                print(f"Call {i+1}: Prompt Tokens={call['prompt_tokens']}, Completion Tokens={call['completion_tokens']}, Total Tokens={call['total_tokens']}")
            
            print("-" * 50)
            
            log_data = {
                "prompt": prompt,
                "expected_tool_call": expected_tools,
                "executed_tool_call": result_tools,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "tp":tp,
                "fp":fp,
                "fn":fn
            }
            
            log_data["llm_calls"] = token_logger.calls
            log_data["total_execution_time_sec"] = round(total_execution_time_sec,2)
            log_data["mcp_request_duration_sec"] = round(mcp_request_duration_sec,2)

            t.log_outputs(log_data)