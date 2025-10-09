# AQG4SD
Automated GraphQL Query Generation from Natural Language User Requirements for Cloud Service Discovery and Selection. 

## Installation and prerequisites 
- **Python** in version 3.12.3
- An API key for **OpenAI**, **Gemini**, or **NVIDIA NIM** 
- An API key for **Infracost** 
- An API key for **LangSmith** (Optional)
- This project hasn't been tested on **Windows** (you may consider installing **WSL2**), it officially only supports **Linux**

### Configuring the environnement
Clone the repo from Github:
```bash
git clone https://github.com/yannramusat/AQG4SD.git
```
```bash
cd AQG4SD
```
Create and activate the virtual environnement (recommended):
```bash
python3 -m venv venv 
```
```bash
source env/bin/activate
```
Install required librairies:
```bash
pip install -r requirements.txt
```
```bash
cd streamlit
```
Create the `.env` file to securely store the API keys:
```bash
touch .env
```
Before filling in `.env`, you need to create an account on OpenAI and Infracost to get your keys:
```bash
OPENAI_API_KEY='YOUR OPENAI API KEY'
INFRACOST_API_KEY='YOUR INFRACOST API KEY'
```

### Launching the MCP Server 
The mode `info` contains a quick overview of the server status and the `debug` mode contains detailed logs for troubleshooting issues: 
```bash
python server_infracost_sse.py --info  
python server_infracost_sse.py --debug 
```

### Launching the Streamlit front interface
Open a new terminal to launch the Client:
```bash
streamlit run app.py --server.headless true
LOG_LEVEL=DEBUG streamlit run app.py --server.headless true 
```

## Evaluating prompt with LangSmith (Unit Test)
First, go to the `evaluation` folder:
```bash
cd evaluation
```
Create a file to store the LangSmith API hey:
```bash
touch .env
```
In .env you need to create account for LangSmith, get you key and paste in env:
```bash
LANGSMITH_API_KEY="YOUR LANGSMITH API KEY"
LANGSMITH_ENDPOINT="https://eu.api.smith.langchain.com"
LANGSMITH_PROJECT="my-infracost-evaluation"
LANGSMITH_TRACING_V2=true
```
Launch your server
```bash
python server_infracost_sse.py --info  
python server_infracost_sse.py --debug 
```
After starting your server, you can run `pytest` to run the first experiment using LangSmith:
```bash
pytest test_agent_tool_call_langsmith.py -s
```

This additionally requires you to manually provide in `.env` the name of the model you want to use for testing: 
```bash
NAME_MODEL_LLM=gpt-4o
```

## Overview of AQG4SD's interface
<p style="text-align:center;">
<img src="Interface_part_1_Streamlit.png"/> 
<figcaption>Preview of AQG4SD's interface and configuration of API keys.</figcaption>
</p>

<p style="text-align:center;"> 
<img src="Interface_part_2_Streamlit.png"/>
<figcaption>AQG4SD agent's responses with the history panel.</figcaption>
</p>

## Contributors
- Yann RAMUSAT, project manager and dev.
- Vincent TRAN, dev.
- Sébastien NGUYEN, dev.

