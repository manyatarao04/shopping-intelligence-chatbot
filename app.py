
import os
import asyncio
import streamlit as st
from dotenv import load_dotenv


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Shopping Intelligence Chatbot",
    page_icon="🛍️",
    layout="wide"
)


# ---------------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------------

# Load credentials from local .env file
load_dotenv()

# Load credentials from Streamlit Cloud Secrets
# If secrets.toml does not exist locally, use an empty dictionary
# Load local .env file
load_dotenv()

# Load Streamlit Cloud secrets safely
for key in ["NVIDIA_API_KEY", "MCP_AUTH_TOKEN"]:
    try:
        value = st.secrets[key]
        os.environ[key] = value
    except (st.errors.StreamlitSecretNotFoundError, KeyError):
        pass


# Import chatbot graph after loading credentials
from orchestration.graph import chatbot_graph


# ---------------------------------
# CHATBOT TITLE
# ---------------------------------

st.title("🛍️ Shopping Intelligence Chatbot")

st.write(
    "Ask questions about shopping data, "
    "product performance, customer patterns "
    "and business recommendations."
)


# ---------------------------------
# INITIALIZE CHAT HISTORY
# ---------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------------------------
# CLEAR CHAT BUTTON
# ---------------------------------

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()


# ---------------------------------
# SIDEBAR INFORMATION
# ---------------------------------

st.sidebar.title("About")

st.sidebar.write(
    """
    This chatbot helps company employees
    understand shopping business data.

    **Capabilities:**
    - Shopping data analytics
    - Product and category analysis
    - Business recommendations
    - What-if scenario analysis
    - General business explanations
    """
)


# ---------------------------------
# DISPLAY PREVIOUS MESSAGES
# ---------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------------------------
# USER INPUT
# ---------------------------------

user_question = st.chat_input(
    "Ask your shopping business question..."
)


# ---------------------------------
# PROCESS USER QUESTION
# ---------------------------------

if user_question:

    # Display user question
    with st.chat_message("user"):
        st.markdown(user_question)

    # Save user question
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_question
        }
    )

    # Generate chatbot response
    with st.chat_message("assistant"):

        with st.spinner("Analysing shopping data..."):

            try:

                response = asyncio.run(
                    chatbot_graph.ainvoke(
                        {
                            "user_question": user_question,
                            "messages": []
                        }
                    )
                )

                answer = response["messages"][-1].content

                st.markdown(answer)

                # Save assistant response
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

            except Exception as e:

                error_message = (
                    "Sorry, something went wrong while "
                    "processing your question. "
                    "Please check that the MCP server "
                    "and NVIDIA API connection are working."
                )

                st.error(error_message)

                print("ERROR:", e)
