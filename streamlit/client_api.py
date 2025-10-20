import requests
from schema_infracost import display_schema
import json 

prompt = "Show me Azure and AWS instances between 2 and 4 CPUs and between 2 and 4 GiB RAM in London."
provider =  "gpt-4o-mini"

data = {
    "prompt": prompt, 
    "provider": provider, #Depends performance from precision model (GPT-4o plus précis que celui du modèle GPT4o-mini )
    "schema_choice": display_schema
}

# ######  CONNEXION ENDPOINT NALA2GRAPHQL ######

# r = requests.post("http://localhost:8082/nala2graphql", json=data) #Endpoint qui permet de traduire en langage naturel vers du GraphQL
# print("Status:",r.status_code)
# raw_graphql_queries = r.json()['graphql_queries']
# print("raw_graphql_queries",raw_graphql_queries)


# ######  CONNEXION ENDPOINT RUN MCP COMPUTATION ######

# graphql_list = json.loads(raw_graphql_queries)  # List[str]
# payload = {"graphql_queries": graphql_list}

# response = requests.post(
#     "http://localhost:8082/run_mcp_computation",
#     json=payload
# ) #Endpoint qui permet de recevoir les calculs sur MCP les résultats

# print("Status:",response.status_code)
# response_json = response.json()
# print("Réponse finale obtenue après MCP",response_json)


# ######  CONNEXION ENDPOINT RUN PURCHASE TO USER ######

# data_2 = {
#     "prompt": prompt, 
#     "provider": provider, #Depends performance from precision model
#     "results_pricing": response_json
# }

# r = requests.post("http://localhost:8082/final_response_purchase", json=data_2) 
# print("Status:",r.status_code)
# print("Reponse pricing:",r.json())


######  CONNEXION ENDPOINT RUN ALL PROCESS ######

r = requests.post("http://localhost:8082/run_all_process", json=data) 
r_json = r.json()
print(f"Réponses finaux pour le modèle {data["provider"]}:",r_json)




