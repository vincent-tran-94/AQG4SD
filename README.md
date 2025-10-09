# AQG4SD
Automated GraphQL Query Generation from Natural Language User Requirements for Cloud Service Discovery and Selection. 

## Installation and prerequisites 
- Version Python 3.12.3
- An API Key for OpenAI, Gemini, or NVIDIA NIM, 
- An API Key for Infracost 
- An API key for Langsmith (Optional)
- This hasn't been tested on Windows (you need to install WSL2), it officially only supports Linux

### Configuring the environnement

```bash
git clone https://gitlab.devolab.cloud/structurit/code/poc-structurit.git 
```
```bash
cd poc-structurit
```
Creation and activation virtual environnement 
```bash
python3 -m venv venv 
```
```bash
source env/bin/activate
```
Install librairies
```bash
pip install -r requirements.txt
```
```bash
cd streamlit
```
Create file to activate API keys
```bash
touch .env
```
In .env you need to create account for OpenAI and Infracost and get you key
```bash
OPENAI_API_KEY='YOUR KEY OPENAI'
INFRACOST_API_KEY='YOUR KEY INFRACOST'
```
### Launching MCP Server 
The mode info contains a quick overview of the server status and mode debug contains for troubleshooting and detailed logs
```bash
python server_infracost_sse.py --info  
python server_infracost_sse.py --debug 
```
### Launching Streamlit
Open a new terminal to launch Client
```bash
streamlit run app.py --server.headless true
LOG_LEVEL=DEBUG streamlit run app.py --server.headless true 
```

## Evaluating prompt with LangSmith (Unit Test)
Firstly, go to evaluation
```bash
cd evaluation
```
Create file to activate API Langsmith
```bash
touch .env
```
In .env you need to create account for LangSmith, get you key and paste in env:
```bash
LANGSMITH_API_KEY="YOUR KEY LANGSMITH"
LANGSMITH_ENDPOINT="https://eu.api.smith.langchain.com"
LANGSMITH_PROJECT="my-infracost-evaluation"
LANGSMITH_TRACING_V2=true
```
Launch your server
```bash
python server_infracost_sse.py --info  
python server_infracost_sse.py --debug 
```
After starting your server, you might want to run pytest to execute the first experiment in Langsmith.
```bash
pytest test_agent_tool_call_langsmith.py -s
```

This additionally requires you to manually provide in .env the name of the model to use for testing: 
```bash
NAME_MODEL_LLM=gpt-4o
```

## Overview of AQG4SD's interface

<img src="Interface_part_1_Streamlit.png"/>
<p style="text-align:center;"> Preview of AQG4SD's interface and configuration of API keys</p>

<img src="Interface_part_2_Streamlit.png"/>
<p style="text-align:center;"> AQG4SD agent's responses with the history panel </p>

## Contributors
- Yann RAMUSAT, project manager and dev.
- Vincent TRAN, dev.
- Sébastien NGUYEN, dev.

