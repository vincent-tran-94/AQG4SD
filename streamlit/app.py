# app.py
import streamlit as st
import asyncio
from test_agent_streamlit import ask_math_question

"""
Charger les .env pour les API
directement sur streamlit
"""

st.title("GPT-4 + LangGraph + MCP STDIO SERVER")
st.markdown("Posez une question relative sur une opération mathématique.")

user_input = st.text_input("Votre question :")
if st.button("Envoyer") and user_input:
    with st.spinner("L'IA réfléchit..."):
        # Exécuter la coroutine dans Streamlit
        response = asyncio.run(ask_math_question(user_input))
        st.success("Réponse de l'IA :")
        st.write(response)
