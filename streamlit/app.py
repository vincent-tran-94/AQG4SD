# app.py
import streamlit as st
import asyncio
from agent import ask_cloud_service_question
import os
import ast
import requests
from dotenv.main import dotenv_values
from schema_infracost import display_schema
from old_schema_infracost import get_schema
from format_graphql import format_graphql_query

FILE_PATH = "results_history.txt"

# ========================
# INITIALISATION
# ========================
def initialize_session():
    if "cleared_file" not in st.session_state:
        clear_history_file()
        st.session_state.cleared_file = True
    if "show_history" not in st.session_state:
        st.session_state.show_history = False
    if "last_response" not in st.session_state:
        st.session_state.last_response = None

def clear_history_file():
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, "w", encoding="utf-8"):
            pass

# ========================
# SIDEBAR
# ========================
def show_sidebar():
    with st.sidebar:
        st.header("🔐 Configuration")

        #Always load specific LangSmith conviguration
        secrets = dotenv_values()
        os.environ["LANGSMITH_TRACING_V2"] = secrets.get('LANGSMITH_TRACING_V2', "")
        os.environ["LANGSMITH_ENDPOINT"] = secrets.get('LANGSMITH_ENDPOINT', "")

        #Automatically loading API keys from environement variables, if set
        default_openai = os.environ.get("OPENAI_API_KEY", "")
        default_gemini = os.environ.get("GEMINI_API_KEY", "")
        default_nvidia = os.environ.get("NVIDIA_API_KEY", "")
        default_infracost = os.environ.get("INFRACOST_API_KEY", "")
        default_langsmith = os.environ.get("LANGSMITH_API_KEY", "")
        default_project_langsmith = os.environ.get("LANGSMITH_PROJECT", "")

        #Optionally loading API keys from .env, if admin logs in
        with st.popover("Admin"):
            st.markdown("Admin panel")
            admin_password = st.text_input("Enter the password:", type="password", key="admin_password")

        if admin_password == secrets.get('VALIDATION', "default"):
            default_openai = secrets.get('OPENAI_API_KEY', "")
            default_gemini = secrets.get('GEMINI_API_KEY', "")
            default_nvidia = secrets.get('NVIDIA_API_KEY', "")
            default_infracost = secrets.get('INFRACOST_API_KEY', "")
            default_langsmith = secrets.get('LANGSMITH_API_KEY', "")
            default_project_langsmith = secrets.get('LANGSMITH_PROJECT', "")

            st.info("Secrets successfully loaded.")

        st.subheader("API Keys")
        st.markdown("Please provide an OpenAI, Gemini or NVIDIA API Key along with an Infracost API Key.")
        openai_key = st.text_input("OpenAI API Key", value=default_openai, type="password", key="openai_key")
        gemini_key = st.text_input("Gemini API Key", value=default_gemini, type="password", key="gemini_key")
        nvidia_key = st.text_input("NVIDIA API Key", value=default_nvidia, type="password", key="nvidia_key")
        infracost_key = st.text_input("Infracost API Key", value=default_infracost, type="password")

        st.subheader("LangSmith Configuration")
        langsmith_name_project = st.text_input("LangSmith Project", value=default_project_langsmith, key="langsmith_name_project")
        langsmith_key = st.text_input("LangSmith API Key", value=default_langsmith, type="password", key="langsmith_key")

        st.session_state["OPENAI_API_KEY"] = openai_key
        st.session_state["GEMINI_API_KEY"] = gemini_key
        st.session_state["NVIDIA_API_KEY"] = nvidia_key
        st.session_state["INFRACOST_API_KEY"] = infracost_key
        st.session_state["LANGSMITH_API_KEY"] = langsmith_key
        st.session_state["LANGSMITH_PROJECT"] = langsmith_name_project
                
        st.header("Tool Call and Response History")
        st.button("📝 Show/Hide tool history", on_click=toggle_history)

        if st.button("🧹 Reset tool history"):
            clear_history_file()
            st.success("History cleared.")

        if st.session_state.show_history:
            display_history()

def toggle_history():
    st.session_state.show_history = not st.session_state.show_history

# ========================
# GESTION DE L’HISTORIQUE
# ========================
import re
from graphql import parse, print_ast
import textwrap
import json

def format_graphql(query: str) -> str:
    try:
        return print_ast(parse(query))
    except Exception:
        return query  

def parse_line(line):
    try:
        # On coupe sur le 1er, 2e et 3e pipe en tolérant 0..n espaces autour,
        # et on laisse tout le reste (y compris d'éventuels '|') dans la 4e colonne.
        parts = re.split(r'\s*\|\s*', line.rstrip("\n"), maxsplit=3)
        if len(parts) < 4:
            return None
        return {
            "USER MESSAGE": parts[0],
            "TOOL NAME": parts[1],
            "TOOL CALLS": parts[2],
            "FINAL RESPONSE": parts[3],
        }
    except Exception:
        return None

def display_history():
    st.subheader("🕓 History of tool results")

    if not os.path.exists(FILE_PATH):
        st.info("No history available.")
        return

    with open(FILE_PATH, "r", encoding="utf-8") as f:
        lines = [l for l in f.readlines() if l.strip() and not l.startswith("-")]

    if lines and "USER MESSAGE" in lines[0]:
        lines = lines[1:]

    if not lines:
        st.info("No history.")
        return

    for i, line in enumerate(lines):
        data = parse_line(line)
        if not data:
            continue

        with st.expander(f"🔍 Query n°{i + 1}", expanded=False):
            # USER MESSAGE
            st.markdown("### 🧾 User Message")
            st.markdown(data.get('USER MESSAGE', ''))

            # TOOL NAME (This field is now only for general display)
            st.markdown("### 🛠️ Tool Name")
            tool_name_display = data.get('TOOL NAME', '')
            st.markdown(tool_name_display)

            # TOOL PARAMETERS (Unified logic to parse all calls)
            st.markdown("### 📡 Tool Parameter(s)")
            raw_calls = data.get("TOOL CALLS", "")
            
            try:
                # Évaluer la chaîne pour obtenir une liste de dictionnaires
                parsed_calls = json.loads(raw_calls)
            except (SyntaxError, ValueError) as e:
                st.warning(f"Error parsing tool calls for entry {i+1}: {e}. Displaying raw content.")
                parsed_calls = raw_calls

            # S'assurer que parsed_calls est une liste pour l'itération
            if not isinstance(parsed_calls, list):
                parsed_calls = [parsed_calls]

            # Afficher chaque appel d'outil individuellement
            for idx, call_args in enumerate(parsed_calls):
                if isinstance(call_args, dict):
                    tool_name = call_args.get("name", "N/A")
                    st.markdown(f"#### Tool Call #{idx+1}: {tool_name}")
                    
                    if tool_name == "process_user_query_async":
                        st.markdown("**Parameter 1: GraphQL Query**")
                        
                        args = call_args.get("args", {})
                        queries = args.get("all_graphql_queries", [])
                        if isinstance(queries, list):
                            for gql_query in queries:
                                formatted_gql = format_graphql_query(str(gql_query))
                                with st.expander(f"Show GraphQL Query"):
                                    st.code(formatted_gql, language="graphql")
                    
                    elif tool_name == "generate_cartesian_queries":
                        st.markdown("**Parameter 1: GraphQL Template** \n**Parameter 2: Parameters**")
                        args = call_args.get("args", {})
                        queries = args.get("graphql_templates", [])
                        params = args.get("param_values", {})

                        if isinstance(queries, list):
                            for gql_query in queries:
                                formatted_gql = format_graphql_query(str(gql_query))
                                with st.expander(f"Show GraphQL Template"):
                                    st.code(formatted_gql, language="graphql")
                        st.code(params, language="json")

            # FINAL RESPONSE
            st.markdown("### ✅ Final Response")
            raw_response = data.get("FINAL RESPONSE", "")
            try:
                cleaned = ast.literal_eval(raw_response)
                final_display = str(cleaned)
            except Exception:
                final_display = raw_response

            st.text_area("Final response", value=final_display, height=300, disabled=False, key=f"final_response_{i}")

# ========================
# INTERFACE STREAMLIT
# ========================

initialize_session()

st.set_page_config(page_title="Cloud Pricing Agent", page_icon="🤖")

st.title("AQG4SD: Automated GraphQL Query Generation for Cloud Service Discovery and Selection")

# User instructions
st.subheader("❓ Discovery and Selection of Cloud Services from User Requirements Defined in Natural Language")
# Result 
st.markdown("**Example Input:** Get AWS instances in Tokyo with Linux that have 1 vCPU and memory have 3.75 GiB RAM.")
st.markdown("**Result Preview:** Here are some AWS EC2 instances in Tokyo with Linux, 1 vCPU, and 3.75 GiB RAM:")

# HTML styling for tighter and clearer layout
st.html(
    """
    <style>
    .card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 10px 15px;
        margin-bottom: 15px;
        font-family: monospace;
        line-height: 1.4;
    }
    .card p {
        margin: 3px 0;
    }
    </style>

    <div class="card">
        <p><strong>Price/hour:</strong> $0.025</p>
        <p><strong>Region:</strong> ap-northeast-1</p>
        <p><strong>Instance type:</strong> m3.medium</p>
        <p><strong>Memory:</strong> 3.75 GiB</p>
        <p><strong>vcpu:</strong> 1</p>
        <p><strong>OS:</strong> Linux</p>
        <p><strong>Description:</strong> Linux/UNIX (Amazon VPC), m3.medium reserved instance applied</p>
        <p><strong>Storage:</strong> 1 x 4 SSD</p>
    </div>

    <div class="card">
        <p><strong>Price/hour:</strong> $0.028</p>
        <p><strong>Region:</strong> ap-northeast-1</p>
        <p><strong>Instance type:</strong> m1.medium</p>
        <p><strong>Memory:</strong> 3.75 GiB</p>
        <p><strong>vcpu:</strong> 1</p>
        <p><strong>OS:</strong> Linux</p>
        <p><strong>Description:</strong> Linux/UNIX (Amazon VPC), m1.medium reserved instance applied</p>
        <p><strong>Storage:</strong> 1 x 410 SSD</p>
    </div>
    """
)

st.subheader("💡 Filter by Purchase Options")

st.markdown("""
You can filter your search by selecting the **purchase options** offered by **AWS** or **Azure**.  
This will adjust the pricing of cloud instances depending on your needs for flexibility, cost, and availability.
            
**AWS Options:** 
- `on_demand` → Flexible choice. Pay only for what you use, with no long-term commitment.  
- `reserved` → Cost-effective for steady workloads. Commit for 1 or 3 years to get lower prices.  
- `spot` → Lowest-cost option. Use unused capacity at a discount, but the instance can be interrupted at any time.  

**Azure Options:** 
- `Consumption` →  Pay-as-you-go model. Ideal for flexibility when you don't want long-term commitments.   
- `Reservation` → Best for predictable workloads. Commit for 1 or 3 years and benefit from reduced rates.  
- `Spot` → Very cost-efficient. Access unused capacity at reduced prices, but availability is not guaranteed.  

**Example search:** *"Show me AWS **reserved** instances in Tokyo with 2 vCPUs and 8 GiB of RAM."* The system will return only the results that match the **reserved** option for AWS.
""")

st.header("🤖 Query Cloud Pricing API")

provider = st.selectbox("Choose a model to use:", options=["GPT-4o (SDL)", "GPT-4o-mini (Schema Instropection)", "Gemini 2.5 Flash (SDL)", "Deepseek-r1 model on NVIDIA NIM (SDL)"])
if provider == "GPT-4o (SDL)":
    provider_choice = "GPT-4o"
    schema_choice = display_schema
elif provider == "GPT-4o-mini (Schema Instropection)":
    provider_choice = "GPT-4o-mini"
    schema_choice = get_schema()
elif provider == "Gemini 2.5 Flash (SDL)":
    provider_choice = "gemini"
    schema_choice = display_schema
elif provider == "Deepseek-r1 model on NVIDIA NIM (SDL)":
    provider_choice = "nvidia"
    schema_choice = display_schema


exemple_questions = [
    "Select a sample question...",
    "Get AWS instances in Tokyo with Linux that have 1 vCPU and memory have 3.75 GiB RAM",
    "Compare Linux instance plans with 1 VCPU/3.75 GB RAM between Oregon and Tokyo region",
    "Get AWS instances available in San Francisco with Windows OS, where vCPUs "
    "are between 1 and 2, and memory is between 2 GiB and 4 GiB",
    "Show me Azure instances between 2 and 4 CPUs and between 2 and 4 GiB RAM in London.",
    "Give me the Azure VMs available in Paris with between 2 and 4 CPUs and between 8 and 16 GB of RAM.",
    "List Azure instances in Canada Central with 8-16 vCPUs and 16-32 GiB of RAM",
    "Show me AWS and Azure instances in San Francisco with 4 vCPUs and 16 GiB RAM.",
    "Show me AWS reserved instances in Tokyo with 2 vCPUs and 8 GiB of RAM.",
    "Show Azure consumption or spot instances in Singapore with 2-4 vCPUs and 8-16 GiB RAM.",
    "List AWS reserved instances in Europe (Frankfurt) with 2-8 vCPUs and 8-16 GiB of RAM.",
    "Compare the cheapest on-demand virtual machine offerings between AWS and Azure in Western Europe, with 8GB RAM and 4 vCPU",
    "Find AWS spot and Azure Consumption instances in London with 2-8 vCPUs and 8-16 GiB RAM.",
    "Display AWS on-demand or reserved instances in Tokyo with 2-4 vCPUs and 8-16 GiB of RAM.",
    "Display Azure reserved instances in Tokyo with 2-4 vCPUs and 8-16 GiB of RAM with a termLength of 3 years."
]

selected_question = st.selectbox(
    "*(Optional) Example inputs:*",
    options=exemple_questions
)

input_value = "" if selected_question == "Select a sample question..." else selected_question

user_input = st.text_input(
    "Ask a question:",
    placeholder = "Enter your question...",
    value = input_value
)

if st.button("Send") and user_input:
    try:
        if (st.session_state["OPENAI_API_KEY"] or st.session_state["GEMINI_API_KEY"] or st.session_state["NVIDIA_API_KEY"]) and (st.session_state["INFRACOST_API_KEY"]):
            if (st.session_state["OPENAI_API_KEY"] and (provider_choice == "GPT-4o") or (provider_choice == "GPT-4o-mini")) or (st.session_state["GEMINI_API_KEY"] and provider_choice == "gemini") or (st.session_state["nvidia_key"] and provider_choice == "nvidia"):
                response = requests.post("http://localhost:8001/set_api_key", json={"api_key": st.session_state["INFRACOST_API_KEY"]}) #Send INFRACOST API KEY to SERVER SSE
                with st.spinner("Processing..."):
                    response = asyncio.run(
                        ask_cloud_service_question(
                            user_input,
                            provider=provider_choice,
                            schema_choice=schema_choice
                        )
                    )
                    st.session_state.last_response = response

                if st.session_state.last_response:
                    st.write(st.session_state.last_response)
            else: 
                st.write("Missing API Key: Please provide an API key for either OpenAI, Gemini or NVIDIA NIM depending on your chosen AI model.")
        else:
            st.write(f"Missing API key: Please provide at least one API key is required either OpenAI, Gemini or NVIDIA NIM, as well as your Infracost API key.")
    except KeyError:
        st.write("An error occurred: Please include an API key for either OpenAI, Gemini or NVIDIA NIM, along with your Infracost API key.")

show_sidebar()