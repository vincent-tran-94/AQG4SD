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
