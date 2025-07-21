from mcp import ClientSession
from mcp.client.sse import sse_client

from dotenv import load_dotenv
import os 
import asyncio

from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from templates_infracost import prompt_template_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from schema_infracost import display_schema
from langchain.prompts import PromptTemplate

all_distinct_memory_instances = [
  '0.5 GiB', '0.613 GiB', '1.0 GiB', '1.7 GiB', '2.0 GiB', '3.75 GiB', '4.0 GiB',
  '5.25 GiB', '6.0 GiB', '7.0 GiB', '7.5 GiB', '8.0 GiB', '10.5 GiB', '12.0 GiB',
  '15.0 GiB', '15.25 GiB', '16.0 GiB', '17.1 GiB', '21.0 GiB', '24.0 GiB',
  '30.5 GiB', '30.0 GiB', '32.0 GiB', '34.2 GiB', '42.0 GiB', '48.0 GiB',
  '60.0 GiB', '60.5 GiB', '61.0 GiB', '64.0 GiB', '68.4 GiB', '72.0 GiB',
  '96.0 GiB', '117.0 GiB', '122.0 GiB', '128.0 GiB', '144.0 GiB', '160.0 GiB',
  '192.0 GiB', '244.0 GiB', '256.0 GiB', '384.0 GiB', '488.0 GiB', '512.0 GiB',
  '576.0 GiB', '732.0 GiB', '768.0 GiB', '976.0 GiB', '1024.0 GiB', '1152.0 GiB',
  '1536.0 GiB', '1952.0 GiB', '2048.0 GiB', '3072.0 GiB', '3904.0 GiB',
  '4096.0 GiB', '6144.0 GiB', '8192.0 GiB', '9216.0 GiB', '12288.0 GiB',
  '16384.0 GiB', '18432.0 GiB', '24576.0 GiB', '32768.0 GiB'
]


distinct_vcpu_instances = [
  '1', '2', '4', '8', '12', '16', '20', '24', '32', '36', '40', '48', '64',
  '72', '96', '128', '192', '224', '448', '896'
]

main_regions_code_instance =  ['eu-south-2', 'il-central-1', 'us-west-1', 'us-iso-east-1', 
                          'me-south-1', 'ap-southeast-3', 'sa-east-1', 'us-gov-west-1', 
                          'ap-southeast-4', 'ap-northeast-2', 'ap-northeast-3', 'eu-west-3', 
                          'us-east-2', 'ap-southeast-1', 'ap-south-1', 'af-south-1', 'eu-north-1', 
                          'eu-south-1', 'eu-central-1', 'mx-central-1', 'us-gov-east-1', 'eu-central-2', 
                          'ap-southeast-5', 'eu-west-2', 'ap-southeast-2', 'ca-west-1', 'us-west-2', 
                          'ap-northeast-1', 'ap-east-1', 'ap-south-2', 'us-east-1', 'me-central-1', 
                          'eu-west-1', 'ca-central-1','ap-southeast-4','ap-southeast-5','cn-north-1'] 

load_dotenv()
OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

async def ask_cloud_service_question(natural_prompt):
    server_url = "http://localhost:8001/sse"
    
    print(f"Connecting to SSE server at {server_url}...")
    
    # Create the connection via SSE transport
    async with sse_client(url=server_url) as streams:
        # Create the client session with the streams
        async with ClientSession(*streams) as session:
            # Initialize the connection
            await session.initialize()
            #natural_prompt = input("Enter your query : ")
            print("\n=== Traitement des requêtes en cours ===")
            tools = await load_mcp_tools(session)
            print("Tools chargés :", [tool.name for tool in tools])

            prompt_agent = PromptTemplate(
                template=prompt_template_agent,
                input_variables=[
                    "database_schema",
                    "all_distinct_memory_instances",
                    "distinct_vcpu_instances",
                    "main_regions_code_instance"
                ],
                template_format="jinja2"
            ).format(
                database_schema=display_schema,
                all_distinct_memory_instances=all_distinct_memory_instances,
                distinct_vcpu_instances=distinct_vcpu_instances,
                main_regions_code_instance=main_regions_code_instance 
            )

            # Create and run the agent (OpenAI or Gemini)
            #Ce modèle n'est pas compatible pour qui fasse correctement l'appel d'outil utilisé
            #agent = create_react_agent("openai:gpt-4", tools=tools, prompt=prompt_agent)

            #Solution: la version openai:gpt-4o que j'ai déjà utilisé pour ADK marche mieux 
            #et aussi pour la version gpt-4.1
            #agent = create_react_agent("openai:gpt-4o", tools=tools, prompt=prompt_agent)
            agent = create_react_agent("openai:gpt-4.1", tools=tools, prompt=prompt_agent)


            try:
                agent_input = {
                    "messages": [HumanMessage(content=natural_prompt)],
                    "database_schema": display_schema,
                    "all_distinct_memory_instances": all_distinct_memory_instances,
                    "distinct_vcpu_instances": distinct_vcpu_instances,
                    "main_regions_code_instance": main_regions_code_instance
                }

                agent_response = await agent.ainvoke(agent_input)

                for message in agent_response["messages"]:
                    if isinstance(message, HumanMessage):
                        user_message = message.content
                        print(f"USER: {message.content}")
                    elif isinstance(message, ToolMessage):
                        # ToolMessage contains the output of a tool call
                        tool_output = message.content
                        print(f"TOOL OUTPUT (from {message.name}, ID: {message.tool_call_id}): {message.content}")
                    elif isinstance(message, AIMessage):
                        # An AIMessage can contain tool calls OR a final answer OR both
                        if message.tool_calls:
                            print("AGENT (Tool Call):")
                            for tool_call in message.tool_calls:
                                print(f"  Tool Name: {tool_call['name']}")
                                list_args_graphql_queries = tool_call['args']['all_graphql_queries']
                                print(f"  Tool Args: {tool_call['args']}")
                                print(f"  Tool ID: {tool_call['id']}")
                        if message.content: # This is typically the final answer or an intermediate thought
                            print(f"AGENT (Response/Thought): {message.content}")
                            write_results_text(user_message, list_args_graphql_queries, tool_output)
                            return message.content
                    else:
                        print("No response from agent.")

                     
            except Exception as e:
                print(f"Erreur lors de l'appel de l'agent : {e}")



def write_results_text(message_user: str, args_graph_queries: list[str], tool_output: list[str]):
    header = "USER MESSAGE | TOOL CALLS | TOOL OUTPUTS"
    separator = "-" * 100 + "\n"
    line = f"{message_user} | {args_graph_queries} | {tool_output} \n"
    file_path = "results_history.txt"

    write_header = not os.path.exists(file_path) or os.path.getsize(file_path) == 0

    with open(file_path, "a", encoding="utf-8") as f:
        if write_header:
            f.write(header)
            f.write(separator)
        f.write(line)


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
