
from langchain_core.messages import HumanMessage

from orchestration.graph import chatbot_graph

question = input("\nEnter your question: ").strip()

if not question:
    print("Please enter a question.")
    raise SystemExit

initial_state = {

    "messages": [
        HumanMessage(content=question)
    ],

    "user_question": question
}

result = chatbot_graph.invoke(initial_state)

print("\nDetected Intent:")
print(result["intent"])

print("\nRouting Reason:")
print(result["routing_reason"])

print("\nChatbot Response:")
print(result["messages"][-1].content)



