# Cloud Pricing Langchain with API Infracost and frontend Streamlit

## Installations and pre-requis 
- Version Python 3.12.3
- Key API OpenAI et Infracost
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
```bash
python server_infracost_sse.py
```
### Launch Streamlit 
Open a new terminal to launch Client
```bash
streamlit run app.py --server.headless true
```
### Interface Streamlit

<img src="Interface_part_1_Streamlit.png"/>
<p style="text-align:center;"> Première aperçu interface Streamlit + Configuration des clés API</p>

<img src="Interface_part_2_Streamlit.png"/>
<p style="text-align:center;"> Réponses du message envoyé par le LLM + Historique de réponse </p>









