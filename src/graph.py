"""LangGraph 主流程定义"""

from langgraph.graph import END, START, StateGraph

from src.state import AgentState
from src.nodes.intent_classifier import intent_classifier_node
from src.nodes.tool_executor import (
    execute_time_tool,
    execute_weather_tool,
    execute_stock_tool,
    execute_email_tool,
    execute_dingtalk_tool,
)
from src.nodes.chat_node import chat_node
from src.nodes.course_node import course_info_node
from src.edges.router import intent_router


def build_graph():
    """构建完整的LangGraph流程图"""
    
    graph = StateGraph(AgentState)
    
    # 添加节点
    graph.add_node("classify_intent", intent_classifier_node)
    graph.add_node("execute_time", execute_time_tool)
    graph.add_node("execute_weather", execute_weather_tool)
    graph.add_node("execute_stock", execute_stock_tool)
    graph.add_node("execute_email", execute_email_tool)
    graph.add_node("execute_dingtalk", execute_dingtalk_tool)
    graph.add_node("course_info", course_info_node)
    graph.add_node("chat", chat_node)
    
    # 添加边
    graph.add_edge(START, "classify_intent")
    
    # 条件路由
    graph.add_conditional_edges(
        "classify_intent",
        intent_router,
        {
            "execute_time": "execute_time",
            "execute_weather": "execute_weather",
            "execute_stock": "execute_stock",
            "execute_email": "execute_email",
            "execute_dingtalk": "execute_dingtalk",
            "course_info": "course_info",
            "chat": "chat",
        },
    )
    
    # 所有工具执行节点和聊天节点都指向END
    graph.add_edge("execute_time", END)
    graph.add_edge("execute_weather", END)
    graph.add_edge("execute_stock", END)
    graph.add_edge("execute_email", END)
    graph.add_edge("execute_dingtalk", END)
    graph.add_edge("course_info", END)
    graph.add_edge("chat", END)
    
    return graph.compile()