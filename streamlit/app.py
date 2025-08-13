# app.py
import streamlit as st
import asyncio
from agent import ask_cloud_service_question
import os
import ast
import requests
from dotenv import load_dotenv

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
        st.header("🔐 API Configuration")
        st.markdown("**Please provide the OpenAI or Gemini API key along with the Infracost key :**")

        #Automatically loading API keys from .env
        default_openai = os.environ.get("OPENAI_API_KEY","")
        default_gemini = os.environ.get("GOOGLE_API_KEY","")
        default_infracost = os.environ.get("INFRACOST_API_KEY", "")

        openai_key = st.text_input("OpenAI API Key", value=default_openai, type="password",key="openai_key")
        gemini_key = st.text_input("Gemini API Key", value=default_gemini, type="password",key="google_key")
        infracost_key = st.text_input("Infracost API Key", value=default_infracost, type="password")

        st.session_state["OPENAI_API_KEY"] = openai_key
        st.session_state["GOOGLE_API_KEY"] = gemini_key
        st.session_state["INFRACOST_API_KEY"] = infracost_key
                
        st.header(" Responses History")
        st.button("Show/Hide History", on_click=toggle_history)

        if st.button("🧹 Reset history"):
            clear_history_file()
            st.success("History cleared.")

        if st.session_state.show_history:
            display_history()


def toggle_history():
    st.session_state.show_history = not st.session_state.show_history



# ========================
# GESTION DE L’HISTORIQUE
# ========================
def parse_line(line):
    parts = [p.strip() for p in line.split("|")]
    if len(parts) < 4:
        return None
    return {
        "USER MESSAGE": parts[0],
        "TOOL NAME": parts[1],
        "TOOL CALLS": parts[2],
        "FINAL RESPONSE": parts[3],
    }

def display_history():
    st.subheader("🕓 History of results with tools")

    if not os.path.exists(FILE_PATH):
        st.info("No history available.")
        return

    with open(FILE_PATH, "r", encoding="utf-8") as f:
        lines = [l for l in f.readlines() if l.strip() and not l.startswith("-")]

    if lines and "USER MESSAGE" in lines[0]:
        lines = lines[1:]

    if not lines:
        st.info("No history available.")
        return

    for i, line in enumerate(lines):
        data = parse_line(line)
        if not data:
            continue

        with st.expander(f"🔍 Prompt with tool n°{i + 1}", expanded=False):
            # USER MESSAGE
            st.markdown("#### Message User")
            st.markdown(f"{data.get('USER MESSAGE', '')}")

            # USER MESSAGE
            st.markdown("#### Tool Name")
            st.markdown(f"{data.get('TOOL NAME', '')}")

            # TOOL CALLS
            st.markdown("#### Results from GraphQL Call Tools")
            try:
                calls_list = ast.literal_eval(data['TOOL CALLS'])
                for call in calls_list:
                    # Affiche avec indentation et format de code
                    st.code(call, language="graphql")
            except Exception:
                st.markdown(data.get('TOOL CALLS', 'No calls Tool available'))

            # FINAL RESPONSE
            st.markdown("#### Final Response")
            raw_response = data.get("FINAL RESPONSE", "")
            try:
                cleaned = ast.literal_eval(raw_response)
            except Exception:
                cleaned = raw_response

            st.markdown(cleaned)


# ========================
# INTERFACE STREAMLIT
# ========================

initialize_session()
load_dotenv()  

st.set_page_config(page_title="Cloud Pricing Agent", page_icon="🤖")

st.title("🤖 AQG4SD: Automated GraphQL Query Generation for Cloud Service Discovery and Selection")

# User instructions
st.markdown("Discovery and selection of cloud services from user requirements defined in natural language.")
# Result 
st.markdown("**Example Input:** Get AWS instances in Tokyo with Linux that have 1 vCPU and memory have 3.75 GiB RAM.")
st.markdown("**Result Preview:** Here are some AWS EC2 instances in Tokyo with Linux, 1 vCPU, and 3.75 GiB RAM:")
# HTML styling for tighter and clearer layout
st.markdown(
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
        <p><strong>OS:</strong> Linux</p>
        <p><strong>Description:</strong> Linux/UNIX (Amazon VPC), m3.medium reserved instance applied</p>
        <p><strong>Storage:</strong> 1 x 4 SSD</p>
    </div>

    <div class="card">
        <p><strong>Price/hour:</strong> $0.028</p>
        <p><strong>Region:</strong> ap-northeast-1</p>
        <p><strong>Instance type:</strong> m1.medium</p>
        <p><strong>Memory:</strong> 3.75 GiB</p>
        <p><strong>OS:</strong> Linux</p>
        <p><strong>Description:</strong> Linux/UNIX (Amazon VPC), m1.medium reserved instance applied</p>
        <p><strong>Storage:</strong> 1 x 410 SSD</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.header("Query Cloud Pricing API")
provider = st.radio("Choose a model to use:", options=["GPT (OpenAI)", "Gemini (Google)"])
provider_choice = "gpt" if "GPT" in provider else "gemini"  # used as parameter

exemple_questions = [
    "Select a sample question...",
    "Get AWS instances in Tokyo with Linux that have 1 vCPU and memory have 3.75 GiB RAM",
    "Compare Linux instance plans with 1 VCPU/3.75 GB RAM between Oregon and Tokyo region",
    "Retrieve all t3.small instances from AWS provider in Canada",
    "Get AWS instances available in San Francisco  with Windows OS, where vCPUs "
    "are between 1 and 2, and memory is between 2 GiB and 4 GiB",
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
        if (st.session_state["OPENAI_API_KEY"] or st.session_state["GOOGLE_API_KEY"]) and (st.session_state["INFRACOST_API_KEY"]):
            if (st.session_state["OPENAI_API_KEY"] and provider_choice == "gpt") or (st.session_state["GOOGLE_API_KEY"] and provider_choice == "gemini"):
                response = requests.post("http://localhost:8001/set_api_key", json={"api_key": st.session_state["INFRACOST_API_KEY"]}) #Send INFRACOST API KEY to SERVER SSE
                with st.spinner("Processing..."):
                    response = asyncio.run(
                        ask_cloud_service_question(
                            user_input,
                            provider=provider_choice
                        )
                    )
                    st.session_state.last_response = response

                if st.session_state.last_response:
                    #st.success("AI Response:")
                    st.write(st.session_state.last_response)
            else: 
                #Error choice model with missing api key 
                st.write("Missing API Key: Please provide an API key for either OpenAI or Gemini with your chosen AI model.")
        else:
            #Error Missing api key
            st.write(f"Missing API key: Please provide at least one API key is required either OpenAI or Gemini as well as your Infracost API key.")
    except KeyError:
        #Error insert api key
        st.write("An error occurred: Please include an API key for either OpenAI or Gemini, along with your Infracost API key.")

show_sidebar()





