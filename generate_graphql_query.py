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
    print("Response Text:", response.text[:200])  # Only print first 1000 characters

    try:
        return response.json()
    except requests.exceptions.JSONDecodeError as e:
        print("JSON Decode Error:", e)
        return {"error": "Response is not JSON", "content": response.text}


database_schema = get_schema_ec2()
natural_query = "Get the list EC2 instances from AWS available in London that have 2 vCPU, 4 GiB RAM, and Linux as the OS."
graphql_query = generate_graphql_from_prompt(natural_query, database_schema)

response = execute_graphql(graphql_query)
print(response)

with open('generate_infracost_ec2.json', 'w') as f:
    json.dump(response, f, indent=2)
