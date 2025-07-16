# app.py
import streamlit as st
import asyncio
from agent_cloud import ask_cloud_service_question
from agent import ask_math_question

st.title("GPT-4 + LangGraph + MCP")
st.markdown("Posez une question relative à la tarification des services cloud d'AWS.")

user_input = st.text_input("Votre question :")
if st.button("Envoyer") and user_input:
    with st.spinner("L'IA réfléchit..."):
        # Exécuter la coroutine dans Streamlit
        response = asyncio.run(ask_cloud_service_question(user_input))
        st.success("Réponse de l'IA :")
        st.write(response)
