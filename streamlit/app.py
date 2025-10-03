import streamlit as st
import asyncio
from agent import ask_cloud_service_question
import os
import ast
import requests
from dotenv import load_dotenv
from schema_infracost import display_schema
from old_schema_infracost import get_schema
from format_graphql import format_graphql_query
import re

FILE_PATH = "results_history.txt"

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

# SIDEBAR
def show_sidebar():
    with st.sidebar:
        st.header("🔐 API Configuration")
        st.markdown("**Please provide an OpenAI or a Gemini API Key along with an Infracost API Key.**")
        default_openai = os.environ.get("OPENAI_API_KEY", "")
        default_gemini = os.environ.get("GEMINI_API_KEY", "")
        default_infracost = os.environ.get("INFRACOST_API_KEY", "")
        default_langsmith = os.environ.get("LANGSMITH_API_KEY", "")
        default_project_langsmith = os.environ.get("LANGSMITH_PROJECT", "")

        st.subheader("API Keys")

        openai_key = st.text_input("OpenAI API Key", value=default_openai, type="password", key="openai_key")
        gemini_key = st.text_input("Gemini API Key", value=default_gemini, type="password", key="gemini_key")
        infracost_key = st.text_input("Infracost API Key", value=default_infracost, type="password")

        st.subheader("LangSmith Configuration")
        langsmith_name_project = st.text_input("LangSmith Project", value=default_project_langsmith, key="langsmith_name_project")

        langsmith_key = st.text_input("LangSmith API Key", value=default_langsmith, type="password", key="langsmith_key")

        st.session_state["OPENAI_API_KEY"] = openai_key
        st.session_state["GEMINI_API_KEY"] = gemini_key
        st.session_state["INFRACOST_API_KEY"] = infracost_key
        st.session_state["LANGSMITH_API_KEY"] = langsmith_key
                
        st.header("Tool Call and Response History")
        st.button("📝 Show/Hide tool history", on_click=toggle_history)

        if st.button("🧹 Reset tool history"):
            clear_history_file()
            st.success("History cleared.")

        if st.session_state.show_history:
            display_history()

def toggle_history():
    st.session_state.show_history = not st.session_state.show_history

def parse_line(line):
    try:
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

    valid_lines = [line for line in lines if parse_line(line)]
    for idx, line in enumerate(valid_lines, start=1):
        data = parse_line(line)
        if not data:
            continue
        
        tool_name_raw = data.get('TOOL NAME', '').strip()
        raw_calls = data.get("TOOL CALLS", "").strip()
        final_response_raw = data.get("FINAL RESPONSE", "")
        
        tool_names_list = []
        all_raw_args_list = []

        try:
            if tool_name_raw.startswith('[') and tool_name_raw.endswith(']'):
                tool_names_list = ast.literal_eval(tool_name_raw)
                if not isinstance(tool_names_list, list):
                    tool_names_list = [tool_name_raw]
            else:
                tool_names_list = [tool_name_raw]
        except Exception:
            tool_names_list = [tool_name_raw]
        
        try:
            if raw_calls.startswith('[') and raw_calls.endswith(']'):
                all_raw_args_list = ast.literal_eval(raw_calls)
                if not isinstance(all_raw_args_list, list):
                    all_raw_args_list = [] 
        except Exception:
            all_raw_args_list = []
        with st.expander(f"**🔍 Query No.{idx}**", expanded=False):
            st.markdown("### 🧾 User Message")
            st.markdown(data.get('USER MESSAGE', ''))
            st.markdown("### 🛠️ Tool Calls and Parameters")
            if tool_names_list and all_raw_args_list:
                for j, (tool_name, tool_args) in enumerate(zip(tool_names_list, all_raw_args_list)):
                    st.markdown(f"#### Call {j+1}: **`{tool_name}`**")

                    # process_user_query_async
                    if tool_name == "process_user_query_async":
                        st.markdown("##### Parameter 1: GraphQL Query (all_graphql_queries)")
                        query_list = tool_args.get('all_graphql_queries', 'N/A')
                        formatted_query_content = format_graphql_query(str(query_list))
                        st.text_area(f"Query {idx}-{j}", value=formatted_query_content, height=250, key=f"query_{idx}_{j}")
                        
                    # generate_cartesian_queries
                    elif tool_name == "generate_cartesian_queries":
                        st.markdown("##### Parameter 1: GraphQL Query (all_graphql_queries)")
                        st.markdown("##### Parameter 2: Parameters (param_values)")

                        templates = tool_args.get('graphql_templates', 'N/A')
                        params = tool_args.get('param_values', 'N/A')

                        formatted_templates_content = ""
                        if isinstance(templates, list):
                            formatted_templates_list = [format_graphql_query(t) for t in templates]
                            formatted_templates_content = "\n\n--- TEMPLATE ---\n\n".join(formatted_templates_list)
                        else:
                            formatted_templates_content = format_graphql_query(str(templates))
                        
                        st.text_area(f"Templates {idx}-{j}", value=formatted_templates_content, height=250, key=f"template_{idx}_{j}")
                        st.text_area(f"Params {idx}-{j}", value=str(params), height=100, key=f"params_{idx}_{j}")
                    
                    else:
                         st.markdown(f"***Warning: Unknown tool arguments format for {tool_name}***")
                         st.text_area(f"Raw Args {idx}-{j}", value=str(tool_args), height=100, key=f"raw_args_{idx}_{j}")
                    
                    st.markdown("---") 

            else:
                st.info(f"Could not parse tool calls or arguments for this query. Raw Tool Name: `{tool_name_raw}`")

            st.markdown("#### ✅ Final Response")
            raw_response = data.get("FINAL RESPONSE", "")
            try:
                cleaned = ast.literal_eval(raw_response)
                final_display = str(cleaned)
            except Exception:
                final_display = raw_response.replace('\\n', '\n')
            st.text_area("Final response content", value=final_display, height=300, disabled=False, key=f"final_response_{idx}")

initialize_session()
load_dotenv() 

st.set_page_config(page_title="Cloud Pricing Agent", page_icon="🤖")
st.title("AQG4SD: Automated GraphQL Query Generation for Cloud Service Discovery and Selection")

# User instructions
st.subheader("❓ Discovery and Selection of Cloud Services from User Requirements Defined in Natural Language")
st.markdown("**Example Input:** Get AWS instances in Tokyo with Linux that have 1 vCPU and memory have 3.75 GiB RAM.")
st.markdown("**Result Preview:** Here are some AWS EC2 instances in Tokyo with Linux, 1 vCPU, and 3.75 GiB RAM:")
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
- `Consumption` →  Pay-as-you-go model. Ideal for flexibility when you don’t want long-term commitments.   
- `Reservation` → Best for predictable workloads. Commit for 1 or 3 years and benefit from reduced rates.  
- `Spot` → Very cost-efficient. Access unused capacity at reduced prices, but availability is not guaranteed.  

**Example search:**  
*"Show me AWS **reserved** instances in Tokyo with 2 vCPUs and 8 GiB of RAM."*  

The system will return only the results that match the **reserved** option for AWS.
""")

st.header("🤖 Query Cloud Pricing API")

provider = st.selectbox("Choose a model to use:", options=["GPT-4o (SDL)","GPT-4o-mini (Schema Instropection)","Gemini 2.5 Flash"])
if provider == "GPT-4o (SDL)":
    provider_choice = "GPT-4o"
    schema_choice = display_schema
elif provider == "GPT-4o-mini (Schema Instropection)":
    provider_choice = "GPT-4o-mini"
    schema_choice = get_schema()
elif provider == "Gemini 2.5 Flash":
    provider_choice = "gemini"
    schema_choice = display_schema
 
exemple_questions = [
    "Select a sample question...",
    "Get AWS instances in Tokyo with Linux that have 1 vCPU and memory have 3.75 GiB RAM",
    "Compare Linux instance plans with 1 VCPU/3.75 GB RAM between Oregon and Tokyo region",
    "Retrieve all t3.small instances from AWS provider in Canada",
    "Get AWS instances available in San Francisco  with Windows OS, where vCPUs "
    "are between 1 and 2, and memory is between 2 GiB and 4 GiB",
        "Show me Azure instances between 2 and 4 CPUs and between 2 and 4 GiB RAM in London.",
    "Give me the Azure VMs available in Paris with between 2 and 4 CPUs and between 8 and 16 GB of RAM.",
    "List Azure instances in Canada Central with 8-16 vCPUs and 16-32 GiB of RAM",
    "Show me AWS and Azure instances in San Francisco with 4 vCPUs and 16 GiB RAM.",
    "Show me AWS reserved instances in Tokyo with 2 vCPUs and 8 GiB of RAM.",
    "Show Azure consumption or spot instances in Singapore with 2-4 vCPUs and 8-16 GiB RAM.",
    "List AWS reserved instances in Europe (Frankfurt) with 2-8 vCPUs and 8-16 GiB of RAM.",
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
        if (st.session_state["OPENAI_API_KEY"] or st.session_state["GEMINI_API_KEY"]) and (st.session_state["INFRACOST_API_KEY"]):
            if (st.session_state["OPENAI_API_KEY"] and (provider_choice == "GPT-4o") or (provider_choice == "GPT-4o-mini")) or (st.session_state["GEMINI_API_KEY"] and provider_choice == "gemini"):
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
                st.write("Missing API Key: Please provide an API key for either OpenAI or Gemini with your chosen AI model.")
        else:
            st.write(f"Missing API key: Please provide at least one API key is required either OpenAI or Gemini as well as your Infracost API key.")
    except KeyError:
        st.write("An error occurred: Please include an API key for either OpenAI or Gemini, along with your Infracost API key.")

show_sidebar()