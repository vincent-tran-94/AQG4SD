# app.py
import streamlit as st
import asyncio
from agent import ask_cloud_service_question
import os
import ast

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

            # Affichage avec <br> pour simuler les retours à la ligne
            st.markdown(cleaned)


# ========================
# INTERFACE STREAMLIT
# ========================
initialize_session()

st.title("Agent IA Cloud Pricing AWS")
st.markdown("Ask a question about AWS Cloud service pricing.")

user_input = st.text_input("Ask question :")

if st.button("Send") and user_input:
    with st.spinner("Processing..."):
        response = asyncio.run(ask_cloud_service_question(user_input))
        st.session_state.last_response = response

show_sidebar()

if st.session_state.last_response:
    #st.success("AI Response:")
    st.write(st.session_state.last_response)





