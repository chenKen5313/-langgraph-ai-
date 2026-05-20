"""闲聊节点 - 处理日常对话"""

from langchain_core.messages import AIMessage
from langchain_ollama import ChatOllama

from src.state import AgentState


def build_chat_reply(user_query: str) -> str:
    """构建闲聊回复"""
    text = user_query.strip()
    
    # 简单规则匹配
    greetings = {"你好", "您好", "hi", "hello", "哈喽", "嗨"}
    thanks = {"谢谢", "thanks", "thank you", "感谢"}
    goodbyes = {"再见", "拜拜", "bye", "goodbye"}
    
    if text in greetings:
        return "你好！我是智能数字人助手，请问有什么可以帮你的？"
    
    if text in thanks:
        return "不客气！有需要随时找我。"
    
    if text in goodbyes:
        return "再见！祝你有美好的一天。"
    
    return ""


def chat_node(state: AgentState) -> dict:
    """闲聊节点 - 先尝试规则匹配，再用LLM"""
    user_query = state.get("user_query", "").strip()
    
    # 先尝试规则匹配
    reply = build_chat_reply(user_query)
    
    if reply:
        return {
            "final_reply": reply,
            "messages": [AIMessage(content=reply)],
        }
    
    # 规则不匹配时使用LLM
    try:
        llm = ChatOllama(
            model="qwen3:0.6b",
            base_url="http://127.0.0.1:11434",
            temperature=0.7,
        )
        
        system_prompt = "你是一个友好、自然的聊天助手，请用中文简洁地回答用户的问题。"
        response = llm.invoke([
            ("system", system_prompt),
            ("human", user_query),
        ])
        
        reply = response.content.strip()
    except Exception as e:
        reply = f"抱歉，我暂时无法回答。错误：{str(e)}"
    
    return {
        "final_reply": reply,
        "messages": [AIMessage(content=reply)],
    }