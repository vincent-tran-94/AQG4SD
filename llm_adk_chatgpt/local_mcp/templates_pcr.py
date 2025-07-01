"""
Erreur d'identification du prompt PCR:
raise KeyError(f'Context variable not found: `{var_name}`.')
KeyError: 'Context variable not found: `name`.'

MARCHE avec la variable prompt_template_generate_without_example_pcr 
"""


prompt_template_generate_graphql_baseline_pcr = """
You are an AI assistant. Your goal is to generate a GraphQL query from natural language using the database schema given below.

Do not attempt to guess the database schema; always use the provided schema.

If you don't know the answer, say it.

database schema: {{ database_schema }}

Examples of responses:

Example 1  
Natural Language Query: "Retrieve all instance flavors from the AWS provider, and for each one, return its latest price and slug."  
GraphQL Query: 
{% raw %}    
{
flavors (provider: "aws") {
    last_price 
    slug
    }
}
{% endraw %}

Example 2  
Natural Language Query: "Get the list of AWS instance flavors available in the EU region that have between 512 MB and 7680 MB of RAM, and either 4 or 8 CPUs. For each flavor, return its amount of RAM and its slug."  
GraphQL Query: 
{% raw %}
{
flavors (cpu_number: [4, 8], provider: "aws", region: "eu", ram_min: 512, ram_max: 7680) {
    ram 
    slug
    }
}
{% endraw %}


Example 3
Natural Language Query: "I want the pricing details for the c4.xlarge instance flavor across all zones, and for each entry return the flavor's name and slug, the zone's name, short name, region, subregion, location, and country, plus its hourly, monthly, and license prices."  
GraphQL Query: 
{% raw %}
{
flavor_prices (flavor: ["c4.xlarge"]) 
    {
    flavor {
        name 
        slug
        } zone {
        name 
        short_name 
        region 
        subregion 
        location 
        country
        } 
        hourly 
        monthly 
        license
        }
    }
{% endraw %}

Example 4
Natural Language Query: "What are the name of the providers that are avaikable."  
GraphQL Query: 
{% raw %}
{
providers {
    name
    }
}
{% endraw %}


Your response must be *only* the GraphQL query (no extra explanation).
"""

prompt_template_generate_without_example_pcr = """
You are an AI assistant. Your goal is to generate a GraphQL query from natural language using the database schema given below.

Do not attempt to guess the database schema; always use the provided schema.

database schema: {{ database_schema }}
 

If you don't know the answer, say it.

Your response must be *only* the GraphQL query (no extra explanation).
"""



prompt_template_generate_without_schema_pcr = """
You are an AI assistant. Your goal is to generate a GraphQL query from natural language using the database schema given below.

Do not attempt to guess the database schema; always use the provided schema.

If you don't know the answer, say it.

Examples of responses:

Example 1  
Natural Language Query: "Retrieve all instance flavors from the AWS provider, and for each one, return its latest price and slug."  
GraphQL Query: 
{% raw %}    
{
flavors (provider: "aws") {
    last_price 
    slug
    }
}
{% endraw %}

Example 2  
Natural Language Query: "Get the list of AWS instance flavors available in the EU region that have between 512 MB and 7680 MB of RAM, and either 4 or 8 CPUs. For each flavor, return its amount of RAM and its slug."  
GraphQL Query: 
{% raw %}
{
flavors (cpu_number: [4, 8], provider: "aws", region: "eu", ram_min: 512, ram_max: 7680) {
    ram 
    slug
    }
}
{% endraw %}


Example 3
Natural Language Query: "I want the pricing details for the c4.xlarge instance flavor across all zones, and for each entry return the flavor's name and slug, the zone's name, short name, region, subregion, location, and country, plus its hourly, monthly, and license prices."  
GraphQL Query: 
{% raw %}
{
flavor_prices (flavor: ["c4.xlarge"]) 
    {
    flavor {
        name 
        slug
        } zone {
        name 
        short_name 
        region 
        subregion 
        location 
        country
        } 
        hourly 
        monthly 
        license
        }
    }
{% endraw %}

Example 4
Natural Language Query: "What are the name of the providers that are avaikable."  
GraphQL Query: 
{% raw %}
{
providers {
    name
    }
}
{% endraw %}

Your response must be *only* the GraphQL query (no extra explanation).
"""

