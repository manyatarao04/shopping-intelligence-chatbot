
import os
import asyncio
import pandas as pd
import plotly.express as px
import streamlit as st

from dotenv import load_dotenv

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Shopping Intelligence Chatbot",
    page_icon="🛍️",
    layout="wide"
)

load_dotenv()

# Load Streamlit Cloud secrets
for key in ["NVIDIA_API_KEY", "MCP_AUTH_TOKEN"]:
    try:
        value = st.secrets[key]
        os.environ[key] = value
    except (st.errors.StreamlitSecretNotFoundError, KeyError):
        pass

from orchestration.graph import chatbot_graph


# --------------------------------
# 2. APPLICATION HEADER
# --------------------------------

st.title("🛍️ Shopping Intelligence Chatbot")

st.write(
    "Ask questions about shopping data, "
    "product performance, customer patterns "
    "and business recommendations."
)


# --------------------------------
# 3. VISUALIZATION FUNCTION
# --------------------------------

def display_visualization(
    visualization_type,
    visualization_data
):

    if not visualization_data:
        return

    if visualization_type == "none":
        return

    data = visualization_data.get("data", [])

    if not data:
        return

    title = visualization_data.get(
        "title",
        "Data Visualization"
    )

    x_key = visualization_data.get("x_key")
    y_key = visualization_data.get("y_key")

    df = pd.DataFrame(data)

    st.markdown("---")
    st.subheader("📊 Data Visualization")
    st.caption(title)

    # --------------------------------
    # BAR CHART
    # --------------------------------

    if visualization_type == "bar":

        if x_key not in df.columns or y_key not in df.columns:
            st.info("Chart data is incomplete.")
            return

        fig = px.bar(
            df,
            x=x_key,
            y=y_key,
            text=y_key,
            title=title
        )

        fig.update_traces(
            textposition="outside"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------
    # PIE CHART
    # --------------------------------

    elif visualization_type == "pie":

        if x_key not in df.columns or y_key not in df.columns:
            st.info("Chart data is incomplete.")
            return

        fig = px.pie(
            df,
            names=x_key,
            values=y_key,
            hole=0.4,
            title=title
        )

        fig.update_traces(
            textinfo="label+percent"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------
    # LINE CHART
    # --------------------------------

    elif visualization_type == "line":

        if x_key not in df.columns or y_key not in df.columns:
            st.info("Chart data is incomplete.")
            return

        fig = px.line(
            df,
            x=x_key,
            y=y_key,
            markers=True,
            title=title
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------
    # TABLE
    # --------------------------------

    elif visualization_type == "table":

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------
    # KPI CARDS
    # --------------------------------

    elif visualization_type == "kpi":

        columns = st.columns(min(len(data[0]), 4))

        for index, (key, value) in enumerate(data[0].items()):

            with columns[index % len(columns)]:

                st.metric(
                    label=key.replace("_", " ").title(),
                    value=value
                )


# --------------------------------
# 4. CHAT SESSION
# --------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


if st.sidebar.button("Clear Chat"):

    st.session_state.messages = []

    st.rerun()


# --------------------------------
# 5. SIDEBAR
# --------------------------------

st.sidebar.title("About")

st.sidebar.write(
    """
    This chatbot helps company employees
    understand shopping business data.

    **Capabilities:**
    - Shopping data analytics
    - Product and category analysis
    - Customer analysis
    - Business recommendations
    - What-if scenario analysis
    - Automatic charts and visualizations
    """
)


# --------------------------------
# 6. DISPLAY CHAT HISTORY
# --------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_visualization(
                message.get("visualization_type", "none"),
                message.get("visualization_data")
            )


# --------------------------------
# 7. EMPLOYEE QUESTION
# --------------------------------

user_question = st.chat_input(
    "Ask your shopping business question..."
)


if user_question:

    # Display user question
    with st.chat_message("user"):

        st.markdown(user_question)

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_question
        }
    )

    # --------------------------------
    # 8. GET CHATBOT RESPONSE
    # --------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "Analysing shopping data and preparing visualizations..."
        ):

            try:

                response = asyncio.run(
                    chatbot_graph.ainvoke(
                        {
                            "user_question": user_question,
                            "messages": []
                        }
                    )
                )

                # Extract text answer
                answer = response["messages"][-1].content

                visualization_type = response.get(
                    "visualization_type",
                    "none"
                )

                visualization_data = response.get(
                    "visualization_data"
                )

                print("\n========== VISUALIZATION DEBUG ==========")
                print("Visualization Type:", visualization_type)
                print("Visualization Data:", visualization_data)
                print("=========================================")
                
                st.markdown(answer)

                # Display relevant chart
                display_visualization(
                    visualization_type,
                    visualization_data
                )

                # Save complete assistant response
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "visualization_type": visualization_type,
                        "visualization_data": visualization_data
                    }
                )

            except Exception as e:

                error_message = (
                    "Sorry, something went wrong while "
                    "processing your question. "
                    "Please check the MCP server and "
                    "NVIDIA API connection."
                )

                st.error(error_message)

                print("ERROR:", repr(e))
