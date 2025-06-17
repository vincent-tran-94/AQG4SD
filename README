# Cloud Pricing Agent Developpment Kit with API Infracost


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
