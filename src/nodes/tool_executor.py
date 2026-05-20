"""工具执行节点 - 根据意图调用相应工具"""

import os
import json

from langchain_core.messages import AIMessage

from src.state import AgentState
from src.tools import (
    get_current_time,
    get_weather_json,
    get_stock_price_cn,
    send_email,
    send_dingtalk_message,
)


def format_time_result(result: dict) -> str:
    """格式化时间查询结果"""
    data = result.get("data", {})
    return f"当前时间：{data.get('current_time', '')}\n日期：{data.get('current_date', '')}\n{data.get('weekday_cn', '')}"


def format_weather_result(result: dict) -> str:
    """格式化天气查询结果"""
    if result.get("code") != 200:
        return result.get("msg", "天气查询失败")
    
    data = result.get("data", {})
    return f"{data.get('city', '')}天气：{data.get('today_weather', '')}\n温度：{data.get('temperature', '')}°C\n湿度：{data.get('humidity', '')}"


def format_stock_result(result: dict) -> str:
    """格式化股票查询结果"""
    if result.get("code") != 200:
        return result.get("msg", "股票查询失败")
    
    data = result.get("data", {})
    change_symbol = "↑" if data.get("change_percent", 0) >= 0 else "↓"
    return f"{data.get('name', '')}({data.get('ticker', '')})\n当前价：{data.get('current_price', '')}\n涨跌：{change_symbol} {data.get('change_percent', '')}%"


def execute_time_tool(state: AgentState) -> dict:
    """执行时间查询工具"""
    result = get_current_time()
    reply = format_time_result(result)
    return {
        "tool_result": result,
        "final_reply": reply,
        "messages": [AIMessage(content=reply)],
    }


def execute_weather_tool(state: AgentState) -> dict:
    """执行天气查询工具"""
    params = state.get("tool_result", {})
    city = params.get("city", "")
    
    if not city:
        reply = "请告诉我要查询哪个城市的天气，例如：北京天气"
        return {
            "final_reply": reply,
            "messages": [AIMessage(content=reply)],
        }
    
    result = get_weather_json(city)
    reply = format_weather_result(result)
    return {
        "tool_result": result,
        "final_reply": reply,
        "messages": [AIMessage(content=reply)],
    }


def execute_stock_tool(state: AgentState) -> dict:
    """执行股票查询工具"""
    params = state.get("tool_result", {})
    stock_code = params.get("stock_code", "")
    
    if not stock_code:
        reply = "请告诉我要查询的股票代码，例如：600519"
        return {
            "final_reply": reply,
            "messages": [AIMessage(content=reply)],
        }
    
    result = get_stock_price_cn(stock_code)
    reply = format_stock_result(result)
    return {
        "tool_result": result,
        "final_reply": reply,
        "messages": [AIMessage(content=reply)],
    }


def execute_email_tool(state: AgentState) -> dict:
    """执行邮件发送工具"""
    user_query = state.get("user_query", "")
    
    # 简单提取邮箱、主题、正文
    import re
    email_pattern = r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})"
    email_match = re.search(email_pattern, user_query)
    
    if not email_match:
        reply = "请提供收件人邮箱地址，例如：发送邮件到 test@example.com 主题：测试 正文：内容"
        return {
            "final_reply": reply,
            "messages": [AIMessage(content=reply)],
        }
    
    to_email = email_match.group(1)
    reply = f"邮件发送功能已准备好，收件人：{to_email}。当前为演示模式，实际邮件不会发送。"
    return {
        "final_reply": reply,
        "messages": [AIMessage(content=reply)],
    }


def execute_dingtalk_tool(state: AgentState) -> dict:
    """执行钉钉消息发送工具"""
    user_query = state.get("user_query", "")
    
    # 提取消息内容（去掉"发钉钉"等关键词）
    content = user_query.replace("发钉钉", "").replace("发送钉钉", "").replace("钉钉消息", "").strip()
    
    if not content:
        reply = "请告诉我要发送的钉钉消息内容，例如：发钉钉 今天下午3点开会"
        return {
            "final_reply": reply,
            "messages": [AIMessage(content=reply)],
        }
    
    webhook_url = os.environ.get("DINGTALK_WEBHOOK", "")
    if webhook_url:
        result = send_dingtalk_message(webhook_url, content)
        reply = result.get("msg", "钉钉消息发送完成")
    else:
        reply = f"钉钉消息内容已准备好：{content}。当前为演示模式，消息不会实际发送。"
    
    return {
        "final_reply": reply,
        "messages": [AIMessage(content=reply)],
    }