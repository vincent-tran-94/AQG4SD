from mcp import ClientSession
from mcp.client.sse import sse_client

import os 
import asyncio

from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from templates_infracost import prompt_template_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from schema_infracost import display_schema
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from server_infracost_sse import reset_result_file
from langchain_core.tracers.context import tracing_v2_enabled

import json
import streamlit as st

from typing import List, Dict


aws_all_distinct_memory_instances = ['0.5 GiB', '1 GiB', '2 GiB', '3.75 GiB', '4 GiB', '5.25 GiB', '6 GiB', 
                                 '7 GiB', '7.5 GiB', '8 GiB', '10.5 GiB', '12 GiB', '15 GiB', '15.25 GiB', 
                                 '16 GiB','21 GiB', '24 GiB', '30.5 GiB', '30 GiB', '32 GiB', '34.2 GiB', '42 GiB', 
                                 '48 GiB', '60 GiB', '61 GiB', '64 GiB','72 GiB', '96 GiB', '122 GiB', '128 GiB', 
                                 '144 GiB', '160 GiB', '192 GiB', '244 GiB', '256 GiB', '384 GiB', '488 GiB', 
                                 '512 GiB', '576 GiB', '732 GiB', '768 GiB', '976 GiB', '1024 GiB', '1152 GiB', 
                                 '1536 GiB', '1952 GiB', '2048 GiB', '3072 GiB', '3904 GiB', '4096 GiB', '6144 GiB', 
                                 '8192 GiB', '9216 GiB', '12288 GiB', '16384 GiB', '18432 GiB', '24576 GiB', 
                                 '32768 GiB' ] 
aws_distinct_vcpu_instances = [
  '1', '2', '4', '8', '12', '16', '20', '24', '32', '36', '40', '48', '64',
  '72', '96', '128', '192', '224', '448', '896'
]
aws_main_regions_code_instance =  ['eu-south-2', 'il-central-1', 'us-west-1', 'us-iso-east-1', 
                          'me-south-1', 'ap-southeast-3', 'sa-east-1', 'us-gov-west-1', 
                          'ap-southeast-4', 'ap-northeast-2', 'ap-northeast-3', 'eu-west-3', 
                          'us-east-2', 'ap-southeast-1', 'ap-south-1', 'af-south-1', 'eu-north-1', 
                          'eu-south-1', 'eu-central-1', 'mx-central-1', 'us-gov-east-1', 'eu-central-2', 
                          'ap-southeast-5', 'eu-west-2', 'ap-southeast-2', 'ca-west-1', 'us-west-2', 
                          'ap-northeast-1', 'ap-east-1', 'ap-south-2', 'us-east-1', 'me-central-1', 
                          'eu-west-1', 'ca-central-1','ap-southeast-4','ap-southeast-5','cn-north-1'] 

#For Azure

all_distinct_memory_instances = [
  '448', '160', '256', '16', '84', '7', '168', '640', '112', '336', '2', '32', '3892', '512', '28', 
  '1800', '456', '875', '252', '504', '11400', '5700', '768', '208', '974', '1008', '14', '96', '1850', 
  '437.5', '0.75', '110', '0.5', '384', '192', '2794', '4', '1024', '432', '1344', '56', '64', '2048', '128', 
  '672', '8', '224', '3.5', '1792', '1'
]
distinct_vcpu_instances = [
  '20', '120', '12', '16', '832', '112', '176', '2', '6', '32', '80', '416', '48', '24', '96', '4', '104', '64', '128', '8', '1'
]
main_regions_code_instance =  ['sgxsingapore1', 'eastus2', 'swedensouth', 'switzerlandnorth', 'jioindiacentral', 'uknorth',
                               'westcentralus', 'koreacentral', 'qatarcentral', 'malaysiawest', 'japanwest', 'koreasouth', 
                               'centralindia', 'francesouth', 'germanynorth', 'mexicocentral', 'australiaeast', 'attnewyork1',
                                'southafricawest', 'usgoviowa', 'usgovarizona', 'northeurope', 'indonesiacentral', 'germanywestcentral'
                                ,'italynorth', 'newzealandnorth', 'bleufrancesouth', 'switzerlandwest', 'bleufrancecentral', 
                                'centralus', 'austriaeast', 'westus2', 'westeurope', 'southindia', 'israelcentral', 'canadacentral',
                                  'southcentralus', 'japaneast', 'southeastasia', 'australiacentral2', 'australiasoutheast', 
                                  'francecentral', 'southafricanorth', 'attdallas1', 'uksouth', 
                                  'eastasia', 'westindia', 'jioindiawest', 'uaenorth', 'northcentralus', 'australiacentral', 
                                  'westus3', 'eastus2euap', 'taiwannorthwest', 'canadaeast', 'norwayeast', 'brazilsoutheast', 
                                  'attdetroit1', 'ukwest', 'attatlanta1', 'uaecentral', 'polandcentral', 'usgovvirginia', 
                                  'eastus', 'swedencentral', 'brazilsouth', 'chilecentral', 'norwaywest', 'spaincentral', 
                                  'israelnorthwest', 'westus'] 


def write_results_text_process_user_query_async(message_user: str,name_tool: str, args_graph_queries: List[str],final_response: str):
    header = "USER MESSAGE | TOOL NAME | TOOL CALLS | FINAL RESPONSE \n"
    line = f"{message_user} | {name_tool} | {args_graph_queries}| {final_response} \n"
    file_path = "results_history.txt"

    write_header = not os.path.exists(file_path) or os.path.getsize(file_path) == 0

    with open(file_path, "a", encoding="utf-8") as f:
        if write_header:
            f.write(header)
        f.write(line)


def write_results_text_generate_cartesian_queries(message_user: str,name_tool: str, args_graph_queries: List[str], args_parameters: Dict[str, List[str]] ,final_response: str):
    header = "USER MESSAGE | TOOL NAME | TOOL CALLS | FINAL RESPONSE \n"
    line = f"{message_user} | {name_tool} | {args_graph_queries},{args_parameters} | {final_response} \n"
    file_path = "results_history.txt"

    write_header = not os.path.exists(file_path) or os.path.getsize(file_path) == 0

    with open(file_path, "a", encoding="utf-8") as f:
        if write_header:
            f.write(header)
        f.write(line)


async def ask_cloud_service_question(natural_prompt: str,provider: str):
    server_url = "http://localhost:8001/sse"
    print(f"Connecting to SSE server at {server_url}...")

    os.environ["OPENAI_API_KEY"] = st.session_state.get("openai_key", "")
    os.environ["GOOGLE_API_KEY"] = st.session_state.get("google_key", "")
    os.environ["LANGCHAIN_API_KEY"] = st.session_state.get("langsmith_key", "")

    project_name = "my-infracost-evaluation"
    with tracing_v2_enabled(project_name): 
        # Connexion SSE
        async with sse_client(url=server_url) as streams:
            async with ClientSession(*streams) as session:
                await session.initialize()
                print("\n=== Traitement des requêtes en cours ===")

                # Import all tools 
                tools = await load_mcp_tools(session)
                print("Tools chargés :", [tool.name for tool in tools])

                # Generate prompt template agent
                prompt_agent = PromptTemplate(
                    template=prompt_template_agent,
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
                    database_schema=display_schema,
                    azure_memory_list=all_distinct_memory_instances, #For Azure
                    azure_vcpu_list=distinct_vcpu_instances,
                    azure_region_list=main_regions_code_instance,
                    aws_memory_list=aws_all_distinct_memory_instances, #For Aws
                    aws_vcpu_list=aws_distinct_vcpu_instances,
                    aws_region_list=aws_main_regions_code_instance,
                )

                if provider == "gpt":
                    print("EXECUTE AGENT GPT 4o")
                    agent = create_react_agent("openai:gpt-4o", tools=tools, prompt=prompt_agent)
                

                elif provider == "gemini":
                    print("EXECUTE GEMINI 2.5 FLASH")
                    llm = ChatGoogleGenerativeAI(
                    model="gemini-2.5-flash",  # Correct model Gemini for new call tool
                    #model="gemini-2.0-flash"
                    google_api_key=os.environ["GOOGLE_API_KEY"]
                    )
                    agent = create_react_agent(llm, tools=tools, prompt=prompt_agent)

                # Create conversation history 
                conversation_history = []
                all_tool_calls = []  

                #Reset results file providing API Infracost
                reset_result_file() 

                #Abort after one tool call
                first_tool_call_done = False
                while not first_tool_call_done: 
                    try:
                        agent_input = {
                            "messages": HumanMessage(content=natural_prompt),
                            "database_schema": display_schema,
                            "all_distinct_memory_instances": all_distinct_memory_instances,
                            "distinct_vcpu_instances": distinct_vcpu_instances,
                            "main_regions_code_instance": main_regions_code_instance
                        }
                    
                        #1. Thinking (Analyse prompt + data contextualisation)
                        response = await agent.ainvoke(agent_input)
                        conversation_history.extend(response["messages"])
                        print("\n=== Thinking ===")
                        print(conversation_history)

                        for message in response["messages"]:
                            if isinstance(message, AIMessage):
                                if message.tool_calls:

                                    #2. Call a tool 
                                    print("\n=== AGENT Tool Call ===")
                                    tool_messages = []
                                    for tool_call in message.tool_calls:
                                        tool_name = tool_call["name"]
                                        tool_args = tool_call["args"]
                                        tool_call_id = tool_call["id"]

                                        print(f"Call tools name: {tool_name}")
                                        print(f"Args: {tool_args}")

                                        all_tool_calls.append(tool_args)

                                        #Wait for result
                                        tool_messages.append(ToolMessage(content=tool_args,tool_call_id=tool_call_id))

                                    # Feed the full conversation history and can continue reasoning after call tool
                                    conversation_history.extend(tool_messages)
                                    print("\n=== Reasoning after call tools ===")
                                    print(conversation_history)

                                    first_tool_call_done = True

                                # Return final answer
                                elif message.content:
                                    final_response = message.content
                                    print("\n=== AGENT FINAL RESPONSE ===")
                                    print(final_response)
                                    convert_to_json_response = json.dumps(final_response)

                                    #Write history
                                    try:
                                        if all_tool_calls and tool_name == "generate_cartesian_queries":
                                            # Fusionner tous les graphql_templates et param_values
                                            merged_templates = []
                                            merged_params = {}

                                            for call in all_tool_calls:
                                                merged_templates.extend(call.get("graphql_templates", []))

                                                for key, values in call.get("param_values", {}).items():
                                                    merged_params.setdefault(key, []).extend(values)

                                            write_results_text_generate_cartesian_queries(
                                                natural_prompt,
                                                tool_name,
                                                merged_templates,
                                                merged_params,
                                                convert_to_json_response
                                            )
                                        #If user not specify a range memory or vcpu
                                        elif all_tool_calls and tool_name == "process_user_query_async":
                                            merged_queries = []
                                            for call in all_tool_calls:
                                                merged_queries.extend(call.get("all_graphql_queries", []))

                                            write_results_text_process_user_query_async(
                                                natural_prompt,
                                                tool_name,
                                                merged_queries,
                                                convert_to_json_response
                                            )
                                    except Exception:
                                        pass

                                    # Write all results to Streamlit
                                    return final_response

                            elif isinstance(message, ToolMessage):
                                print(f"TOOL OUTPUT (from {message.name}): {message.content}")

                    except Exception as e:
                        print("Error execution Agent: {e}")
                    

if __name__ == "__main__":
    print("Launching MCP Server via SSE...")
    try:
        asyncio.run(ask_cloud_service_question()) 
    except KeyboardInterrupt:
        print("\nMCP Server (SSE) stopped by user.")
    except Exception as e:
        print(f"MCP Server (SSE) encountered an error: {e}")
    finally:
        print("MCP Server (SSE) process exiting.")
