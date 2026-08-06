import asyncio
import logging

import streamlit as st

from rag_retrieval.llm import LlmModel

logger = logging.getLogger(__name__)


def build_ui() -> None:
    logging.info("Streamlit add Chat ")
    st.title("Echo Bot")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # React to user input
    if prompt := st.chat_input("was ist Ihre Frage ?"):
        # Display user message in chat message container
        with st.chat_message("user"):
            st.markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        #response = f"Echo: {prompt}"
        model:LlmModel = LlmModel()
        response = asyncio.run( model.ask_with_tools(prompt))

        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            st.markdown(response)
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})

build_ui()