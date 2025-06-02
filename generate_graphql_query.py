import os
import mysql.connector
from dotenv import load_dotenv
import openai
from langchain.prompts import PromptTemplate 
from templates_infracost import prompt_template_agent
from infracost_schema import get_schema_ec2
import json

# Load environment variables
load_dotenv()
OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
INFRACOST_API_KEY = os.getenv("INFRACOST_API_KEY")

openai.api_key = OPENAI_API_KEY

client = openai.OpenAI()

prompt_agent = PromptTemplate(
    template=prompt_template_agent,
    input_variables=["database_schema"],
    template_format="jinja2"
)


def generate_graphql_from_prompt(prompt: str, database_schema: dict) -> str:
    system_prompt = prompt_agent.format(database_schema=database_schema) 
    
    response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ],
    temperature=0
)
    
    
    #sql = response['choices'][0]['message']['content']
    graphql = response.choices[0].message.content
    
    print("GraphQL Query-------")
    print(graphql)
    return graphql
    #return response


def execute_graphql(graphql_query, authorization_token=INFRACOST_API_KEY):
    import requests

    headers={"X-Api-Key":authorization_token,"Content-Type": "application/json"}

    response = requests.post(
        "https://pricing.api.infracost.io/graphql",
        json={"query": graphql_query},
        headers=headers
    )
    if response.status_code != 200:
        return f"Erreur {response.status_code}: {response.text}"

    # Print debug info
    print("Status Code:", response.status_code)
    print("Response Text:", response.text[:200])  # Only print first 200 characters

    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("JSON Decode Error:", e)
        return {"error": "Response is not JSON", "content": response.text}


def get_absolute_lower_price(response):
    products = response["data"]["products"]
    min_price_product = None
    min_price = float("inf")
    description = ""

    for product in products:
        attrs = {attr["key"]: attr["value"] for attr in product.get("attributes", [])}

        instance_type = attrs.get("instanceType", "N/A")
        memory = attrs.get("memory", "N/A")
        operating_system = attrs.get("operatingSystem", "N/A")
        storage = attrs.get("storage", "N/A")

        for price_info in product.get("prices", []):
            try:
                price = float(price_info.get("USD", "0"))
                if price > 0 and price < min_price:
                    min_price = price
                    description = price_info.get("description", "")
                    min_price_product = {
                        "price": price,
                        "description": description,
                        "instance_type": instance_type,
                        "memory": memory,
                        "os": operating_system,
                        "storage": storage
                    }
            except ValueError:
                continue

    return min_price_product


if __name__ ==  "__main__":  
    database_schema = get_schema_ec2()
    natural_query = "Get the list instances from AWS available in Singpapore that have 1 vCPU, 3.75 GiB RAM, and Linux as the OS with each prices."
    graphql_query = generate_graphql_from_prompt(natural_query, database_schema)

    response = execute_graphql(graphql_query)
    #print(response)

    get_lower_price = input("Do you want to get the lower price? (yes/no): ").strip().lower()
    if get_lower_price in ("yes", "y", "oui", "o"):
        product = get_absolute_lower_price(response)
        if product:
            print("Le prix du produit le moins cher est:", format(product["price"], '.5f'), "USD")
            print("Instance Type:", product["instance_type"])
            print("Memory:", product["memory"])
            print("OS:", product["os"])
            print("Description:", product["description"])
            print("Storage:",product["storage"])
        else:
            print("Aucun produit avec un prix valide trouvé.")

    """
    Après avoir fait la découverte on souhaite de faire une sélection des meilleurs services avec une fonction spécifique en python.
    On créée un autre prompt en python pour demander si je souhaiterai de récupérer en triant tout les prix les moins chers au plus cher par exemple 
    (Il faut penser à filtrer des prix qui sont différents de 0)
    ou de demander les différents options prix par rapport au vendeur (Option d'achat, Durée de l'engagement, Type d'offre, offre d'achat)
    Et de demander de quel type instance on pourrait sélectionner (t3.micro,m2.medium par exemple)
    Une fois qui a été demandé, on affichera les données selon le besoin si non on affichera qui ne contient pas d'informations
    """


    with open('generate_infracost_ec2.json', 'w') as f:
        json.dump(response, f, indent=2)
