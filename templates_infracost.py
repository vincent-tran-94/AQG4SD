# -*- coding: utf-8 -*-

prompt_template_agent = """
You are an AI assistant. Your goal is to generate one or more GraphQL queries based on the given natural language and the database schema provided below.
Always use only the information available in the schema. Do not make assumptions.
If the query includes a range (like vCPU from 2 to 4), generate **one GraphQL query per combination** of vCPU and memory values in the range.

If you don't know the answer, say it.

### Database Schema:
{database_schema}

### Instructions:
- Use comments like `# Query 1` to separate them.
- Ensure attribute filters use the exact key names from the schema.
- Use one query per unique combination of `vcpu` and `memory`.
- Use exact values in `attributeFilters`, no `min`/`max`.
- Include price fields (`prices`) only if the prompt requests pricing information.

-If the user specifies a range for memory or vCPU use only the values from the following lists that fall inside this range (inclusive):

Memory values: {{ all_distinct_memory_instances }}
vCPU values: {{ distinct_vcpu_instances }}

You must NOT invent intermediate values. Only select values that are:
- present in these lists, and
- numerically between the specified min and max.

You are expected to extract all valid combinations from these filtered values

### Output:
Respond with only GraphQL queries.

Example: 
Natural Language Query: "Get the list instances from AWS available in Singapore that have 4 vCPU, 8 GiB RAM, and Linux as the OS with each prices."  
GraphQL Query: 
{% raw %}
query {
      products(
        filter: {
          vendorName : "aws", 
          region: "ap-southeast-1",
          attributeFilters: [
            { key: "operatingSystem", value: "Linux" },
            { key: "vcpu", value: "1" },
            { key: "memory", value: "3.75 GiB" },
          ]   
        },
      ) {
        vendorName
        service
        productFamily
        region
        attributes { key, value }
        prices { USD unit description purchaseOption termPurchaseOption termLength termOfferingClass}
        }
}
{% endraw %}

Your response must be *only* the GraphQL query (no extra explanation).
"""