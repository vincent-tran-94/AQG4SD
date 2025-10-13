import requests
from schema_infracost import display_schema
data = {
    "prompt": "Show Azure consumption or spot instances in Singapore with 2-4 vCPUs and 8-16 GiB RAM.", 
    "provider": "gpt-4o", #Depends performance from precision model
    "schema_choice": display_schema
}

r = requests.post("http://localhost:8082/nala2graphql", json=data)
print(r.status_code)
print(r.json()) 