"""路由函数 - 根据意图决定执行路径"""

from src.state import AgentState


def intent_router(state: AgentState) -> str:
    """根据意图分类结果路由到对应节点"""
    route = state.get("route", "chat")
    
    routing_map = {
        "get_time": "execute_time",
        "get_weather": "execute_weather",
        "get_stock": "execute_stock",
        "send_email": "execute_email",
        "send_dingtalk": "execute_dingtalk",
        "course_info": "course_info",
        "chat": "chat",
    }
    
    return routing_map.get(route, "chat")