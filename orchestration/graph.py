from langgraph.graph import StateGraph, START, END

from orchestration.state import ChatState

from orchestration.nodes import (
    classify_node,
    shopping_agent_node,
    general_node,
    fallback_node
)


# --------------------------------
# 1. Route based on detected intent
# --------------------------------

def route_by_intent(state: ChatState):

    intent = state["intent"]

    if intent in [
        "analytics",
        "recommendation",
        "scenario"
    ]:
        return "shopping_agent"

    elif intent == "general":
        return "general"

    else:
        return "fallback"


# --------------------------------
# 2. Create LangGraph
# --------------------------------

builder = StateGraph(ChatState)


builder.add_node("classify", classify_node)

builder.add_node(
    "shopping_agent",
    shopping_agent_node
)

builder.add_node("general", general_node)

builder.add_node("fallback", fallback_node)


# --------------------------------
# 3. Define workflow
# --------------------------------

builder.add_edge(START, "classify")


builder.add_conditional_edges(
    "classify",
    route_by_intent,
    {
        "shopping_agent": "shopping_agent",
        "general": "general",
        "fallback": "fallback"
    }
)


builder.add_edge("shopping_agent", END)

builder.add_edge("general", END)

builder.add_edge("fallback", END)


# --------------------------------
# 4. Compile graph
# --------------------------------

chatbot_graph = builder.compile()

