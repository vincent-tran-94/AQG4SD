import requests
from schema_infracost import display_schema

data = {
    "prompt": "Show me Azure instances between 2 and 4 CPUs and between 2 and 4 GiB RAM in London.", 
    "provider": "gpt-4o", #Depends performance from precision model
    "schema_choice": display_schema
}

# r = requests.post("http://localhost:8082/nala2graphql", json=data) #Endpoint qui permet de traduire en langage naturel vers du GraphQL
# print("Status:",r.status_code)

# raw_graphql_queries = r.json()['graphql_queries']
# print("raw_graphql_queries",raw_graphql_queries)

# graphql_list = json.loads(raw_graphql_queries)  # List[str]

# payload = {"graphql_queries": graphql_list}

# response = requests.post(
#     "http://localhost:8082/run_mcp_computation",
#     json=payload
# ) #Endpoint qui permet de recevoir les calculs sur MCP les résultats

# print("Status:",response.status_code)
# print("Réponse finale obtenue après MCP",response.json())

#Final response all process 
r = requests.post("http://localhost:8082/run_all_process", json=data) 
r_json = r.json()
print("Réponses finaux",r_json)




