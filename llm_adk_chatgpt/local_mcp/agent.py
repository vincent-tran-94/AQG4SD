from google.adk.models.lite_llm import LiteLlm
from pathlib import Path
import os
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, SseServerParams
from local_mcp.infracost_schema import get_schema_ec2
import jinja2
from local_mcp.templates_infracost import prompt_template_agent
import logging
import json


PATH_TO_YOUR_MCP_SERVER_SCRIPT = str((Path(__file__).parent / "server_infracost_adk.py").resolve())

load_dotenv()
OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")
MODEL_GPT_4O = "openai/gpt-4o"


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

env = jinja2.Environment()
template = env.from_string(prompt_template_agent)
schema_dict = get_schema_ec2()

# Convertir le schéma Pydantic en texte lisible
database_schema_str = json.dumps(schema_dict, indent=2)

# Rendu du prompt final
rendered_prompt = template.render(
    database_schema=database_schema_str,
    all_distinct_memory_instances=all_distinct_memory_instances,
    distinct_vcpu_instances=distinct_vcpu_instances
)


root_agent = LlmAgent(
    name="assistant",
    model=LiteLlm(model=MODEL_GPT_4O,api_key=OPENAI_API_KEY), # LiteLLM model string format
    instruction=rendered_prompt,
    tools=[
        MCPToolset(
            connection_params=SseServerParams(
                url="http://localhost:8001/sse",
            ),
            tool_filter= None
        )
    ],
)


