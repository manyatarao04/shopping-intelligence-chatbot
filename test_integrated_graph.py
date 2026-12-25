import asyncio

from orchestration.graph import chatbot_graph


async def main():

    question = "Show me the top 5 products based on total spending."

    print("\nUSER QUESTION:")
    print(question)

    response = await chatbot_graph.ainvoke(
        {
            "user_question": question,
            "messages": []
        }
    )

    print("\nFINAL CHATBOT RESPONSE:")

    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
    