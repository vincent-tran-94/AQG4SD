# Cloud Pricing Langchain with API Infracost and frontend Streamlit

## Installations and pre-requis 
- Version Python 3.12.3
- Key API OpenAI, Gemini, Infracost and Langsmith
- No compatible Windows (need install WSL) only Linux

### Configuration environnement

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
### Launch Server 
The mode info contains a quick overview of the server status and mode debug contains for troubleshooting and detailed logs
```bash
python server_infracost_sse.py --info  
python server_infracost_sse.py --debug 
```
### Launch Streamlit 
Open a new terminal to launch Client
```bash
streamlit run app.py --server.headless true
LOG_LEVEL=DEBUG streamlit run app.py --server.headless true 
```

### Evaluate prompt with Langsmith (Unit Test)
Firstly, go to evaluation
```bash
cd evaluation
```
Create file to activate API Langsmith
```bash
touch .env
```
In .env you need to create account for Langsmith, get you key and paste in env:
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

### Interface Streamlit

<img src="Interface_part_1_Streamlit.png"/>
<p style="text-align:center;"> Preview of AQG4SD's interface and configuration of API keys</p>

<img src="Interface_part_2_Streamlit.png"/>
<p style="text-align:center;"> AQG4SD agent's responses with the history panel </p>










