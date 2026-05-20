from typing import Annotated, TypedDict, List
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    """LangGraph 共享状态定义"""
    
    messages: Annotated[List[BaseMessage], add_messages]
    user_query: str
    tool_result: dict
    final_reply: str
    route: str