import os
from dotenv import load_dotenv
import openai
from langchain.prompts import PromptTemplate 
from templates_infracost import prompt_template_agent
from infracost_schema import get_schema_ec2
import json
import requests

# Load environment variables
load_dotenv()
OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")

openai.api_key = OPENAI_API_KEY

client = openai.OpenAI()

all_disctinct_memory_instances = [
  '0.5 GiB', '0.613 GiB', '1.0 GiB', '1.7 GiB', '2.0 GiB', '3.75 GiB', '4.0 GiB',
  '5.25 GiB', '6.0 GiB', '7.0 GiB', '7.5 GiB', '8.0 GiB', '10.5 GiB', '12.0 GiB',
  '15.0 GiB', '15.25 GiB', '16.0 GiB', '17.1 GiB', '21.0 GiB', '24.0 GiB',
  '30.5 GiB', '30.0 GiB', '32.0 GiB', '34.2 GiB', '42.0 GiB', '48.0 GiB',
  '60.0 GiB', '60.5 GiB', '61.0 GiB', '64.0 GiB', '68.4 GiB', '72.0 GiB',
  '96.0 GiB', '117.0 GiB', '122.0 GiB', '128.0 GiB', '144.0 GiB', '160.0 GiB',
  '192.0 GiB', '244.0 GiB', '256.0 GiB', '384.0 GiB', '488.0 GiB', '512.0 GiB',
  '576.0 GiB', '732.0 GiB', '768.0 GiB', '976.0 GiB', '1024.0 GiB', '1152.0 GiB',
  '1536.0 GiB', '1952.0 GiB', '2048.0 GiB', '3072.0 GiB', '3904.0 GiB',
  '4096.0 GiB', '6144.0 GiB', '8192.0 GiB', '9216.0 GiB', '12288.0 GiB',
  '16384.0 GiB', '18432.0 GiB', '24576.0 GiB', '32768.0 GiB'
]


distinct_vcpu_instances = [
  '1', '2', '4', '8', '12', '16', '20', '24', '32', '36', '40', '48', '64',
  '72', '96', '128', '192', '224', '448', '896'
]


prompt_agent = PromptTemplate(
    template=prompt_template_agent,
    input_variables=["database_schema","all_distinct_memory_instances","disctinct_vcpu_instances"],
    template_format="jinja2"
)


def generate_graphql_queries(prompt: str, database_schema: dict) -> list:
    system_prompt = prompt_agent.format(database_schema=database_schema,
                                        all_distinct_memory_instances=
                                        all_disctinct_memory_instances,
                                        distinct_vcpu_instances=distinct_vcpu_instances)
    
    #print("System_prompt:",system_prompt)
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )
    
    graphql_response = response.choices[0].message.content
    print(graphql_response)
    
    # Séparer les requêtes avec un motif clair (par exemple "# Query")
    graphql_queries = [q.strip() for q in graphql_response.split("# Query") if "query" in q]
    graphql_queries = [f"query{q[q.find('{'):]}" for q in graphql_queries]  # Nettoyage
    
    return graphql_queries

def batch_execute_graphql(queries: list) -> list:
    results = []
    for i, query in enumerate(queries):
        print(f"\n--- Executing Query {i + 1} ---")
        response = execute_graphql(query)
        results.append(response)
    return results


def execute_graphql(graphql_query, authorization_token=INFRACOST_API_KEY):
    headers={"X-Api-Key":authorization_token,
             "Content-Type": "application/json"}

    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": graphql_query},
        headers=headers
    )
    if response.status_code != 200:
        return f"Erreur {response.status_code}: {response.text}"

    # Print debug info
    print("Status Code:", response.status_code)
    print("Response Text:", response.text[:100])  # Only print first 100 characters

    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("JSON Decode Error:", e)
        return {"error": "Response is not JSON", "content": response.text}



def get_all_lowest_prices(responses):
    all_min_prices = []

    for response in responses:
        products = response.get("data", {}).get("products", [])
        if not products:
            continue  # Ignore si la liste est vide

        min_price = float("inf")
        min_price_product = None

        for product in products:
            attrs = {attr["key"]: attr["value"] for attr in product.get("attributes", [])}
            instance_type = attrs.get("instanceType", "N/A")
            memory = attrs.get("memory", "N/A")
            operating_system = attrs.get("operatingSystem", "N/A")
            storage = attrs.get("storage", "N/A")
            region = product.get("region", "N/A")  

            for price_info in product.get("prices", []):
                try:
                    price = float(price_info.get("USD", "0"))
                    unit = price_info.get("unit", "N/A")
                    description = price_info.get("description", "")

                    #Règle prix ne doit pas égal à 0 et les prix doit être en heures (d'après l'article)
                    if price > 0 and price < min_price and unit == "Hrs":
                        min_price = price
                        min_price_product = {
                            "price": price,
                            "unit": unit,
                            "region": region,
                            "description": description,
                            "instance_type": instance_type,
                            "memory": memory,
                            "os": operating_system,
                            "storage": storage
                        }
                except (ValueError, TypeError):
                    continue

        if min_price_product:
            all_min_prices.append(min_price_product)

    # Comparaison finale de tous les prix minimaux
    if all_min_prices:
        return min(all_min_prices, key=lambda x: x["price"])
    else:
        return None


if __name__ ==  "__main__":  
    database_schema = get_schema_ec2()
    # natural_query = """
    # Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 4, and memory is between 4 GiB and 8 GiB with each prices.
    # and Get AWS instances available in Paris with Windows where vCPUs are between 2 and 8, and memory is between 2 GiB and 6 GiB with each prices.
    # """
    #natural_query = "Get AWS instances in Singapore with Linux that have 1 vCPU and memory have 3.75 GiB RAM with each prices and in Las Vegas with Linux that have 1 vCPU and memory have 3.75 GiB wih each prices. "
    natural_query = "Get AWS instances available in Singapore with Linux OS, where vCPUs are between 1 and 4, and memory is between 4 GiB and 8 GiB with each prices."
    graphql_queries = generate_graphql_queries(natural_query, database_schema)
    results = batch_execute_graphql(graphql_queries)

    # Optional: write all responses to file
    with open('multiple_graphql_results.json', 'w') as f:
        json.dump(results, f, indent=2)

    get_lower_price = input("Do you want to get the lower price? (unit: Hrs) (yes/no): ").strip().lower()
    if get_lower_price in ("yes", "y", "oui", "o"):
        result = get_all_lowest_prices(results)
        print(result)

    """
    Après avoir fait la découverte on souhaite de faire une sélection des meilleurs services avec une fonction spécifique en python.
    On créée un autre prompt en python pour demander si je souhaiterai de récupérer en triant tout les prix les moins chers au plus cher par exemple 
    (Il faut penser à filtrer des prix qui sont différents de 0)
    ou de demander les différents options prix par rapport au vendeur (Option d'achat, Durée de l'engagement, Type d'offre, offre d'achat)
    Et de demander de quel type instance on pourrait sélectionner (t3.micro,m2.medium par exemple)
    Une fois qui a été demandé, on affichera les données selon le besoin si non on affichera qui ne contient pas d'informations
    """
