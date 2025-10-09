import requests

data = {
  "prompt": "Show me Azure and AWS instances between 2 and 4 CPUs and between 2 and 4 GiB RAM in London.",
  "provider": "gpt-4o"
}
# data = { 
#     "graphql_query": """query {\n  products(\n    filter: {\n      vendorName: \"aws\",\n      region: \"ap-southeast-1\",\n      attributeFilters: [\n        { key: \"vcpu\", value: \"4\" },\n        { key: \"memory\", value: \"8 GiB\" }\n      ]\n    }\n  ) {\n    vendorName\n    service\n    productFamily\n    region\n    attributes { key value }\n    prices { USD unit description purchaseOption termLength }\n  }\n}\n"""
# }

r = requests.post("http://localhost:8082/nala2graphql", json=data)
#r = requests.post("http://localhost:8082/mcp", json=data)
print(r.status_code)
print(r.text)