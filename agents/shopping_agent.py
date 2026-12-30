
import os

from dotenv import load_dotenv
from fastmcp import Client
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

from llm.nvidia_model import llm


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

MCP_SERVER_URL = "https://shopping-chatbot-mcp.onrender.com/mcp"

MCP_AUTH_TOKEN = os.getenv("MCP_AUTH_TOKEN")

if not MCP_AUTH_TOKEN:
    raise RuntimeError("MCP_AUTH_TOKEN is missing!")


# ==========================================
# 2. SHOPPING AGENT SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are a Shopping Intelligence Assistant
for internal company employees.

Your job is to analyse shopping business data
and provide useful business insights.

You have access to 14 MCP tools.

GENERAL RULES:

1. Use MCP tools whenever shopping data is required.
2. Never invent numbers, statistics or results.
3. Explain results in simple English.
4. Use headings, bullet points and tables.
5. Provide recommendations based on actual data.
6. Clearly explain assumptions in calculations.

DATASET LIMITATIONS:

7. The dataset contains customer purchase records.
8. Use 'records' instead of 'orders' or 'transactions'.
9. Use 'average spending per record' instead of
   'average order value'.
10. Use 'total recorded spending' instead of
    confirmed revenue or profit.
11. The dataset does not contain product costs,
    stock quantities or transaction dates.
12. Never claim to calculate actual profit,
    profit margins, inventory requirements or
    monthly sales forecasts.
13. Do not recommend increasing stock without
    actual inventory information.

SCENARIO ANALYSIS:

14. Clearly distinguish actual historical data
    from hypothetical scenario calculations.
15. Do not assume discounts caused an increase
    in customer purchases.
16. Do not assume a particular increase in demand
    unless the user provides that assumption.
17. For hypothetical discounts, use the
    calculate_discount_scenario MCP tool.
18. Explain that actual profit impact cannot be
    calculated because product costs are missing.
19. Never present hypothetical calculations as
    guaranteed or predicted outcomes.
20. When the user asks for a discount scenario,
    pass the requested discount rate to the tool.
21. Use the tool's calculated figures exactly.
    Do not recalculate or modify its results.

RECOMMENDATIONS:

22. Base recommendations on observed spending,
    product interest and category performance.
23. Explain why each recommendation is useful.
24. Mention missing information whenever it
    affects the recommendation.

UNRELATED QUESTIONS:

25. Politely reject questions unrelated to
    shopping business intelligence.

26. Do not use terms such as high-margin,
    profitable or low-margin because product
    cost information is unavailable.

27. Do not recommend specific inventory
    quantities or inventory expansion.

28. Marketing recommendations must be
    presented as suggestions, not proven
    business outcomes.

29. Do not claim that a product or category
    is growing or declining because the dataset
    does not contain historical dates.

30. Before calculating a scenario, identify
    exactly which records or customer groups
    are affected by the hypothetical change.

31. If the user does not specify the affected
    group, clearly state the assumption.

32. Show the calculation formula and original
    values used when explaining scenarios.

33. Do not use historical differences between
    discounted and non-discounted records as
    proof that discounts increase demand.

34. Use the word 'records' consistently.

35. Never describe recorded spending as
    confirmed revenue.

36. Do not use 'average order value',
    'number of orders' or 'transaction volume'.

37. All monetary values are in USD.
    Always use the $ symbol.

38. Distinguish observed facts from possible
    business opportunities.

39. Do not claim that a recommendation will
    increase spending or customer demand.

40. Never imply that this chatbot implements
    machine learning, predictive modeling,
    inventory optimization or forecasting.

41. When calculating averages, use exact totals
    and record counts whenever available.

42. When answering questions involving numerical
    comparisons, rankings, distributions or scenarios,
    include a compact table containing the relevant
    numerical data whenever available from MCP tools.

43. Include only actual values returned by MCP tools
    or correctly calculated scenario results.

44. Never invent missing chart values.

45. If the question does not need a chart, provide
    a normal text answer.

46. Keep the answer understandable even when no
    visualization is displayed.
"""


# ==========================================
# 3. RUN THE SHOPPING INTELLIGENCE AGENT
# ==========================================

async def run_shopping_agent(question: str) -> str:

    print("\nConnecting Shopping Agent to MCP...")

    mcp_client = Client(
        MCP_SERVER_URL,
        auth=MCP_AUTH_TOKEN
    )

    async with MCPAdapter(mcp_client) as adapter:

        # Retrieve all available MCP tools
        tools = await adapter.list_tools()

        print(
            f"Successfully connected to {len(tools)} MCP tools."
        )

        # Verify that all 14 MCP tools are available
        if len(tools) != 14:
            raise RuntimeError(
                f"Expected 14 MCP tools, but connected to "
                f"{len(tools)} tools."
            )

        # Create Shopping Intelligence Agent
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=SYSTEM_PROMPT
        )

        print("Shopping Intelligence Agent is ready.")

        # Send employee question to the agent
        response = await agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": question
                    }
                ]
            }
        )

        # Extract final response
        answer = response["messages"][-1].content

        return answer


# ==========================================
# 4. GET ANSWER + VISUALIZATION DATA
# ==========================================

async def run_shopping_agent_with_visualization(
    question: str
) -> dict:

    # --------------------------------------
    # STEP 1: Get normal written answer
    # --------------------------------------

    answer = await run_shopping_agent(question)

    # --------------------------------------
    # STEP 2: Set default visualization
    # --------------------------------------

    visualization_type = "none"
    visualization_title = ""
    x_key = ""
    y_key = ""
    visualization_data = []

    question_lower = question.lower()

    # --------------------------------------
    # STEP 3: Identify top-products question
    # --------------------------------------

    is_top_products_question = (
        "top" in question_lower
        and "product" in question_lower
    )

    # --------------------------------------
    # STEP 4: Fetch actual data from MCP
    # --------------------------------------

    if is_top_products_question:

        print("\nFetching actual product data from MCP...")

        async with Client(
            MCP_SERVER_URL,
            auth=MCP_AUTH_TOKEN
        ) as client:

            result = await client.call_tool(
                "get_top_products",
                {
                    "sort_by": "total_spend",
                    "limit": 5
                }
            )

            raw_data = result.structured_content

            print("\nRaw MCP visualization data:")
            print(raw_data)

            # Handle MCP response structure
            if isinstance(raw_data, dict):

                visualization_data = raw_data.get(
                    "result",
                    []
                )

            else:

                visualization_data = raw_data

        # ----------------------------------
        # STEP 5: Configure bar chart
        # ----------------------------------

        if visualization_data:

            visualization_type = "bar"

            visualization_title = (
                "Top 5 Products by Total Recorded Spending"
            )

            x_key = "item_purchased"

            y_key = "total_purchase_amount"

    # --------------------------------------
    # STEP 6: Print debugging information
    # --------------------------------------

    print("\n========== VISUALIZATION RESULT ==========")

    print("Type:", visualization_type)

    print("Title:", visualization_title)

    print("X Key:", x_key)

    print("Y Key:", y_key)

    print("Data:", visualization_data)

    print("==========================================")

    # --------------------------------------
    # STEP 7: Return complete result
    # --------------------------------------

    return {
        "answer": answer,
        "visualization_type": visualization_type,
        "visualization_title": visualization_title,
        "x_key": x_key,
        "y_key": y_key,
        "visualization_data": visualization_data
    }
