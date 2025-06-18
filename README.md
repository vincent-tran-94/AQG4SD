# Cloud Pricing Agent Developpment Kit with API Infracost

## Project Objectives

This diagram illustrates the functional architecture of an AI-based decision support system for cloud service pricing. 
The user interacts with the system by sending a request, such as a question about the cost of a specific cloud service. This request is handled by an AI agent built on GPT-4 and integrated with an Agent Development Kit. GPT-4’s main role is to interpret the user's request and dynamically generate a corresponding GraphQL query. This query is then sent to a local server through a protocol called Model Context Protocol, which acts as a bridge between the AI agent and the Infracost Cloud Pricing API. The local server executes the GraphQL request against the Infracost API, which returns the pricing details of the requested cloud services. These details are retrieved by the AI agent, interpreted, and formatted into a clear response that is returned to the user. This architecture enables a seamless integration between GPT-4’s natural language understanding capabilities and Infracost’s precise cloud pricing data, delivering an efficient and automated decision support solution. 

<img src="llm_adk_chatgpt/local_mcp/images_readme/Architecture_ADK_IA.png"/>

## Installations and pre-requis 
- Version Python 3.12.3
- Key API OpenAI et Infracost
- No compatible Windows (need install WSL) only Linux

### Configuration environnement
```bash
git clone https://gitlab.devolab.cloud/structurit/contributions-des-stagiaires/vincent-tran.git
```
```bash
cd vincent-tran
```

Creation and activation virtual environnement 
```bash
python3 -m venv env
```
```bash
source env/bin/activate
```
Install librairies
```bash
pip install -r requirements.txt
```
Create file in directory llm_adk_chatgpt/local_mcp/.env
```bash
cd llm_adk_chatgpt/local_mcp/
touch .env
```
In .env you need to create account for OpenAI and Infracost and get you key
```bash
OPENAI_API_KEY='YOUR KEY OPENAI'
INFRACOST_API_KEY='YOUR KEY INFRACOST'
```
### Launch Server
```bash
cd llm_adk_chatgpt/local_mcp/
python server_infracost.py
```

### Launch Client
Open a new terminal to launch Client
```bash
cd llm_adk_chatgpt
adk web
```

### Interface ADK 
Here you find the first impression of interface ADK (Agent Developpment Kit) 

<img src="llm_adk_chatgpt/local_mcp/images_readme/interface_adk.png"/>

You can insert you prompt what you want research the list services for Cloud Pricing.
In the context, the Cloud Pricing was based in AWS Instances.

### Upgrade last version google-adk 
If a new version of google-adk is released, upgrade your package accordingly.
```bash
source env/bin/activate
pip install --upgrade google-adk 
```

### Evaluation metrics

The evalset approach utilizes a dedicated dataset called an "evalset" for evaluating agent-model interactions. Similar to a test file, the evalset contains example interactions. However, an evalset can contain multiple, potentially lengthy sessions, making it ideal for simulating complex, multi-turn conversations. Due to its ability to represent complex sessions, the evalset is well-suited for integration tests. These tests are typically run less frequently than unit tests due to their more extensive nature.

In ```llm_adk_chatgpt/local_mcp``` there are two sets of 
files available for evaluation:
```
evalset_EVALSET_ID.evalset.json
.adk/eval_history/local_mcp/evalset_EVALSET_ID.evalset_result.json
```

The first file is an evalset file that contains multiple "evals," each representing a distinct session. Each eval consists of one or more turns, which include the user query, the expected tool usage, the expected intermediate agent responses, and a reference response.

The second file contains result metrics generated from the evalset, which evaluate the agent's final response.
It calculates the total number of passes and fails for each response output.

In the ADK web UI, you can analyze a side-by-side comparison of the actual vs. expected outputs to identify the scores that caused the failures.

<img src="llm_adk_chatgpt/local_mcp/images_readme/Pass_requests.png"/>

<p style="text-align:center;">Results of Pass</p>

<img src="llm_adk_chatgpt/local_mcp/images_readme/Failed_requests.png"/>

<p style="text-align:center;">Results of Failed</p>

<img src="llm_adk_chatgpt/local_mcp/images_readme/Caused_Failed_requests.png"/>

<p style="text-align:center;">Identify comparison Actual vs Expected outputs</p>