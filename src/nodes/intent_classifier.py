"""意图分类节点 - 使用规则匹配确定用户意图，避免LLM幻觉"""

import re
from typing import Tuple

from src.state import AgentState

# 意图关键词定义
INTENT_KEYWORDS = {
    "get_time": ["几点", "时间", "现在", "日期", "星期", "几号", "今天"],
    "get_weather": ["天气", "气温", "温度", "下雨", "刮风", "预报"],
    "get_stock": ["股票", "股价", "行情", "涨", "跌"],
    "send_email": ["邮件", "发邮件", "email", "发送邮件"],
    "send_dingtalk": ["钉钉", "发钉钉", "钉钉消息"],
    "course_info": ["课程", "培养目标", "考核", "教学", "学时", "学分", "任课", "课程内容"],
    "chat": ["你好", "您好", "hi", "hello", "谢谢", "再见"],
}

# 城市名称提取模式
CITY_PATTERN = re.compile(r"(北京|上海|广州|深圳|杭州|重庆|成都|武汉|南京|苏州|西安|天津|郑州|长沙|青岛|沈阳|大连|宁波|无锡|济南|合肥|佛山|福州|厦门|哈尔滨|石家庄|长春|昆明|南宁|常州|泉州|温州|金华|嘉兴|绍兴|台州|烟台|潍坊|临沂|唐山|保定|廊坊|中山|惠州|江门|珠海|汕头|湛江|肇庆|揭阳|清远|韶关|梅州|河源|潮州|汕尾|云浮|阳江|茂名|桂林|柳州|梧州|北海|玉林|贵港|钦州|百色|河池|来宾|崇左|贺州|防城港|南宁|贵阳|遵义|毕节|安顺|铜仁|黔东南|黔南|黔西南|昆明|曲靖|玉溪|保山|昭通|丽江|普洱|临沧|楚雄|红河|文山|西双版纳|大理|德宏|怒江|迪庆|拉萨|日喀则|昌都|林芝|山南|那曲|阿里|西安|宝鸡|咸阳|渭南|铜川|延安|榆林|汉中|安康|商洛|兰州|嘉峪关|金昌|白银|天水|武威|张掖|平凉|酒泉|庆阳|定西|陇南|临夏|甘南|西宁|海东|海北|黄南|海南|果洛|玉树|海西|银川|石嘴山|吴忠|固原|中卫|乌鲁木齐|克拉玛依|吐鲁番|哈密|昌吉|博尔塔拉|巴音郭楞|阿克苏|克孜勒苏|喀什|和田|伊犁|塔城|阿勒泰|石河子|阿拉尔|图木舒克|五家渠|北屯|铁门关|双河|可克达拉|昆玉|胡杨河|新星|香港|澳门|台北)")

# 股票代码提取模式
STOCK_PATTERN = re.compile(r"(\d{6})")


def extract_city(text: str) -> str:
    """从文本中提取城市名称"""
    match = CITY_PATTERN.search(text)
    return match.group(1) if match else ""


def extract_stock_code(text: str) -> str:
    """从文本中提取股票代码"""
    match = STOCK_PATTERN.search(text)
    return match.group(1) if match else ""


def classify_intent(text: str) -> Tuple[str, dict]:
    """使用规则匹配分类用户意图"""
    text = text.strip()
    
    # 优先匹配精确关键词
    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                params = {}
                if intent == "get_weather":
                    params["city"] = extract_city(text)
                elif intent == "get_stock":
                    params["stock_code"] = extract_stock_code(text)
                return intent, params
    
    # 默认归类为聊天
    return "chat", {}


def intent_classifier_node(state: AgentState) -> dict:
    """意图分类节点"""
    user_query = state.get("user_query", "").strip()
    intent, params = classify_intent(user_query)
    
    return {
        "route": intent,
        "user_query": user_query,
        "tool_result": params,
    }