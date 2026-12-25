
from langgraph.graph import MessagesState

class ChatState(MessagesState):

    user_question: str

    intent: str

    routing_reason: str
