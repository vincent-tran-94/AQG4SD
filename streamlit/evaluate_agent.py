import os
import asyncio
from langsmith import evaluate
from langsmith.schemas import Run, Example
from langchain.agents import create_react_agent
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp.client.sse import sse_client
from mcp import ClientSession
from schema_infracost import display_schema
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv
import json
from typing import List, Dict
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.agents import AgentAction, AgentFinish

load_dotenv()
print("LangChain API Key loaded?", bool(os.environ.get("LANGCHAIN_API_KEY")))
print("Project:", os.environ.get("LANGCHAIN_PROJECT"))
print("Endpoint:", os.environ.get("LANGSMITH_ENDPOINT"))

LLM_PROVIDER_TO_EVALUATE = "gpt" 

#For Aws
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

prompt_template_content = """
You are an AI agent designed to answer questions about cloud pricing.

Your goal is to parse user queries and use the provided tools to get a pricing answer.

**You must always output a tool call to fulfill the user's request.**

**Do NOT respond with conversational text. Do NOT ask clarifying questions.**

**Your final output MUST be a tool call in this exact format:**
Thought: I need to determine the user's request, extract the necessary parameters, and call the correct tool.
Action: `tool_name`
Action Input: `tool_input_json_object`

**Important Context and Tools:**
- Available tools: {tools}
- Tool names: {tool_names}

**Provider-Specific Details:**
- **AWS CPU list:** {aws_vcpu_list}
- **AWS Memory list:** {aws_memory_list}
- **Azure CPU list:** {azure_vcpu_list}
- **Azure Memory list:** {azure_memory_list}
- **Database Schema:** {database_schema}

**Previous steps in this conversation:**
{agent_scratchpad}
"""

async def setup_agent():
    server_url = "http://localhost:8001/sse"
    async with sse_client(url=server_url) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)

            prompt_template = PromptTemplate(
                template=prompt_template_content,
                input_variables=["tools", "tool_names", "agent_scratchpad"]
            )

            partial_prompt = prompt_template.partial(
                database_schema=display_schema,
                azure_memory_list=all_distinct_memory_instances,
                azure_vcpu_list=distinct_vcpu_instances,
                azure_region_list=main_regions_code_instance,
                aws_memory_list=aws_all_distinct_memory_instances,
                aws_vcpu_list=aws_distinct_vcpu_instances,
                aws_region_list=aws_main_regions_code_instance
            )

            if LLM_PROVIDER_TO_EVALUATE == "gpt":
                print("EXECUTION DE L'AGENT GPT 4o")
                llm = ChatOpenAI(model="gpt-4o", temperature=0)
            elif LLM_PROVIDER_TO_EVALUATE == "gemini":
                print("EXECUTION DE L'AGENT GEMINI 2.5 FLASH")
                llm = ChatGoogleGenerativeAI(
                    model="gemini-2.5-flash",
                    google_api_key=os.environ["GOOGLE_API_KEY"]
                )
            else:
                raise ValueError("LLM_PROVIDER_TO_EVALUATE doit être 'gpt' ou 'gemini'")
            
            agent = create_react_agent(llm, tools=tools, prompt=partial_prompt)
            return agent

loop = asyncio.get_event_loop()
agent_instance = loop.run_until_complete(setup_agent())

def predict_assistant(example: dict) -> dict:
    input_content = example.get('inputs', example).get('input', '')
    human_message = HumanMessage(content=input_content)
    async def invoke_agent():
        return await agent_instance.ainvoke({
            "messages": [human_message],
            "intermediate_steps": []
        })
    response = loop.run_until_complete(invoke_agent())
    return {"response": response}

def check_tool_call(run: Run, example: Example) -> dict:

    expected_tool_call = "`generate_cartesian_queries`" 
    
    agent_response = run.outputs['response']
    
    tool_call_name = "No tool call"
    if isinstance(agent_response, AIMessage) and agent_response.tool_calls:
        tool_call_name = agent_response.tool_calls[0].get("name")
    elif isinstance(agent_response, AgentAction):
        tool_call_name = agent_response.tool

    print(f"Expected tool call: {expected_tool_call}")
    print(f"Agent's tool call: {tool_call_name}")
    score = 1 if tool_call_name == expected_tool_call else 0
    comment = f"Expected: {expected_tool_call}, Found: {tool_call_name}"
    return {"score": score, "key": "single_tool_call", "comment": comment}

dataset_name = "Evalset_Test_Agent"

experiment_results = evaluate(
    predict_assistant, 
    data=dataset_name,
    evaluators=[check_tool_call], 
    experiment_prefix=f"sql-agent-single-tool-calling-{LLM_PROVIDER_TO_EVALUATE}", 
    metadata={"version": f"Infracost agent with {LLM_PROVIDER_TO_EVALUATE}"},
)

print(f"Evaluation complete. Results: {experiment_results}")
