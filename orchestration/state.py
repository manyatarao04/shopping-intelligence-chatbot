from typing import Any, Optional
from langgraph.graph import MessagesState


class ChatState(MessagesState):
    user_question: str
    intent: str
    routing_reason: str

    # Stores structured data for charts and tables
    visualization_data: Optional[dict[str, Any]] = None

    # Stores the type of visualization to display
    visualization_type: Optional[str] = None
