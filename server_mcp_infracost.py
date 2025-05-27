from mcp.server.fastmcp import FastMCP
import requests
import os
from dotenv import load_dotenv

load_dotenv()
mcp = FastMCP("Test application Infracost")
INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")

"""
Serveur MCP qui va permettre d'interroger des requêtes GraphQL à travers l'API Infracost
le serveur va retourner une réponse qui contient une liste des produits en fonction leur offres de prix 
désigné par le client
"""


@mcp.tool()
def query_infracost_graphql(query: str) -> str:
    """Interroge l'API GraphQL d'Infracost avec une requête personnalisée"""
   
    headers={"X-Api-Key": INFRACOST_API_KEY,"Content-Type": "application/json"}

    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": query},
        headers=headers
    )
    if response.status_code != 200:
        return f"Erreur {response.status_code}: {response.text}"
    
    # Formater pour affichage (optionnel)
    try:
        data = response.json()
        products = data["data"]["products"]
        output = []
        for product in products:  
            attrs = {attr["key"]: attr["value"] for attr in product.get("attributes", [])}

            instance_type = attrs.get("instanceType", "N/A")
            memory = attrs.get("memory", "N/A")
            operating_system = attrs.get("operatingSystem", "N/A")
            clock_speed = attrs.get("clockSpeed", "N/A")

            price_info = product.get("prices", [{}])[0]
            usd_price = price_info.get("USD", "0")
            description = price_info.get("description", "")

            # Lors de la requête, si le prix vaut 0, ignorer les prix à 0  
            try:
                if float(usd_price) == 0.0:
                    continue
            except ValueError:
                continue

            output.append(
                f"Price: {usd_price} USD\n"
                f"Instance Type: {instance_type}\n"
                f"Memory: {memory}\n"
                f"OS: {operating_system}\n"
                f"Clock Speed: {clock_speed}\n"
                f"Description: {description}\n"
                "---------------------------"
            )
        return "\n".join(output) 
    except Exception as e:
        return f"Erreur de parsing : {str(e)}"

def input_parameters_request(region, val_os, val_vcpu, val_memory): 
    graphql_fields = f"""
    query {{
      products(
        filter: {{
          vendorName : "aws", 
          region: "{region}", 
          attributeFilters: [
            {{ key: "operatingSystem", value: "{val_os}" }},
            {{ key: "vcpu", value: "{val_vcpu}" }},
            {{ key: "memory", value: "{val_memory}" }},
          ]   
        }},
      ) {{
        vendorName
        service
        productFamily
        region
        attributes {{ key, value }}
        prices {{ USD description }} 
      }}
    }}
    """
    return graphql_fields

@mcp.tool()
def get_cheapest_aws_instances(
    region: str = "",
    operating_system: str = "",
    vcpu: str = "",
    memory: str = "",
) -> str:
    """
    Get cheapest AWS EC2 instances for given specs like vCPU, memory, and region.
    """
    graphql_query = input_parameters_request(
        region,
        operating_system,
        vcpu,
        memory,
    )

    #Sauvegarde sur un fichier log 
    with open("graphql_debug.log", "w") as f:
        f.write("=== Requete GraphQL envoyee ===\n")
        f.write(graphql_query + "\n")

    return query_infracost_graphql(graphql_query)


if __name__ == "__main__":
    mcp.run()