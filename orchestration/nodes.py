from typing import Literal

from pydantic import BaseModel, Field

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

from orchestration.state import ChatState
from llm.nvidia_model import llm
from agents.shopping_agent import run_shopping_agent_with_visualization


# --------------------------------
# 1. Intent Classification
# --------------------------------

class IntentResult(BaseModel):

    intent: Literal[
        "analytics",
        "recommendation",
        "scenario",
        "general",
        "unsupported"
    ]

    reason: str = Field(
        description="Explain why this intent was selected"
    )


intent_classifier = llm.with_structured_output(IntentResult)


async def classify_node(state: ChatState):

    question = state["user_question"]

    decision = await intent_classifier.ainvoke([

        
SystemMessage(
    content="""
    You are an intent classifier for a
    Shopping Business Intelligence Chatbot.

    Classify the user's question into exactly
    ONE of these five categories.

    1. analytics:
    Questions that require analysing actual
    shopping dataset information.

    Examples:
    - Show the top 5 products.
    - Which category has the highest spending?
    - Analyse customer purchase patterns.
    - Show spending by season.

    2. recommendation:
    Questions asking for suggestions or
    business improvements based on shopping data.

    Examples:
    - Which categories should we focus on?
    - How can we improve product performance?
    - Suggest marketing strategies using our data.

    3. scenario:
    Questions involving hypothetical changes
    or what-if calculations.

    Examples:
    - What if we offer a 10% discount?
    - What happens if product prices increase?
    - Calculate the effect of a price reduction.

    4. general:
    Questions asking for definitions, explanations
    or general knowledge about shopping and
    business intelligence concepts.

    Examples:
    - What is business analytics?
    - What is customer segmentation?
    - Explain business intelligence.
    - What is total spending?
    - What is data analysis?

    IMPORTANT:
    A question asking what a business concept
    means is GENERAL, even if that concept is
    related to shopping analytics.

    Do not classify a definition or explanation
    question as analytics just because it contains
    the word business, shopping, sales or analytics.

    5. unsupported:
    Questions unrelated to shopping, retail,
    business intelligence or business concepts.

    Examples:
    - Who won the FIFA World Cup?
    - Write a poem about a mountain.
    - What is the capital of Japan?

    CLASSIFICATION RULES:

    - Questions requiring actual dataset results
      are analytics.
    - Questions asking for business suggestions
      are recommendation.
    - Questions involving hypothetical changes
      are scenario.
    - Questions asking for explanations or
      definitions are general.
    - Unrelated questions are unsupported.

    Return only the structured classification
    and a short reason.
    """
),

        HumanMessage(content=question)

    ])

    print("Detected Intent:", decision.intent)

    return {
        "intent": decision.intent,
        "routing_reason": decision.reason
    }


# --------------------------------
# 2. Shopping Intelligence Agent
# --------------------------------


async def shopping_agent_node(state: ChatState):

    question = state["user_question"]

    print("\nPassing question to Shopping Intelligence Agent...")

    result = await run_shopping_agent_with_visualization(question)

    answer = result["answer"]

    visualization_type = result["visualization_type"]

    visualization_data = {
        "title": result["visualization_title"],
        "x_key": result["x_key"],
        "y_key": result["y_key"],
        "data": result["visualization_data"]
    }

    print("\nVisualization Type:", visualization_type)

    return {
        "messages": [AIMessage(content=answer)],
        "visualization_type": visualization_type,
        "visualization_data": visualization_data
    }

# --------------------------------
# 3. General Conversation Node
# --------------------------------

async def general_node(state: ChatState):

    question = state["user_question"]

    response = await llm.ainvoke([

        SystemMessage(
            content="""
            You are an assistant for a shopping company.

            Respond briefly to greetings and
            explain general business concepts.

            Do not invent company-specific
            sales or profit information.
            """
        ),

        HumanMessage(content=question)

    ])

    return {
        "messages": [response]
    }


# --------------------------------
# 4. Fallback Node
# --------------------------------

def fallback_node(state: ChatState):

    return {
        "messages": [
            AIMessage(
                content=(
                    "I am a shopping business intelligence "
                    "assistant. I can help with sales, "
                    "business analysis and recommendations. "
                    "Please ask a related question."
                )
            )
        ]
    }

