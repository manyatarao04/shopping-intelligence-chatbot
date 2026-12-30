
import asyncio

from orchestration.graph import chatbot_graph

test_questions = [
    {
        "category": "Analytics",
        "question": "Show me the top 5 products based on total spending."
    },
    {
        "category": "Recommendation",
        "question": "Which product categories should the company focus on?"
    },
    {
        "category": "Scenario Analysis",
        "question": "What would happen if we offered a 10% discount?"
    },
    {
        "category": "General",
        "question": "What is business analytics?"
    },
    {
        "category": "Unsupported",
        "question": "Who won the FIFA World Cup?"
    }
]


async def main():

    for test in test_questions:

        print("\n" + "=" * 60)
        print("TEST CATEGORY:", test["category"])
        print("USER QUESTION:", test["question"])
        print("=" * 60)

        try:
            response = await chatbot_graph.ainvoke(
                {
                    "user_question": test["question"],
                    "messages": []
                }
            )

            print("\nCHATBOT RESPONSE:")
            print(response["messages"][-1].content)

            print("\nTEST RESULT: EXECUTED - MANUAL VERIFICATION REQUIRED")

        except Exception as error:

            print("\nTEST RESULT: FAILED")
            print("ERROR:", error)


if __name__ == "__main__":
    asyncio.run(main())

