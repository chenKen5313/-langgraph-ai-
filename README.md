# AI Agent 数字人 - LangGraph 改造版

基于 LangGraph 的智能数字人助手，通过显式流程控制替代传统 Agent 的自主决策模式，有效避免低算力模型的幻觉问题。

## 项目背景

### 原架构问题
- LLM 自主决定是否调用工具
- 低算力模型（如 qwen3:0.6b）容易产生幻觉
- 例如查询当前日期时，模型可能输出错误的日期

### LangGraph 改造方案
- **规则匹配意图**：使用关键词匹配识别用户意图，避免 LLM 幻觉
- **显式路由控制**：流程清晰可控，每个节点职责明确
- **工具调用可靠**：时间、天气等查询直接调用工具，保证准确性

## 项目结构

```
-langgraph-ai-/
├── app.py                         # Flask 入口
├── requirements.txt               # 依赖列表
├── 《智能应用系统设计》课程介绍.md   # RAG 知识库
├── public/                        # 前端静态文件
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── resources/                     # 资源文件
│   └── avatar.jpg
└── src/
    ├── state.py                   # 共享状态定义
    ├── graph.py                   # LangGraph 流程定义
    ├── tools.py                   # 工具函数
    ├── nodes/
    │   ├── intent_classifier.py   # 意图分类节点（规则匹配）
    │   ├── tool_executor.py       # 工具执行节点
    │   ├── chat_node.py           # 闲聊节点
    │   └── course_node.py         # 课程 RAG 节点
    └── edges/
        └── router.py              # 条件路由函数
```

## 流程图

```
用户输入
    ↓
意图分类（规则匹配）
    ↓
条件路由
    ├── get_time     → 执行时间工具 → END
    ├── get_weather  → 执行天气工具 → END
    ├── get_stock    → 执行股票工具 → END
    ├── send_email   → 执行邮件工具 → END
    ├── send_dingtalk→ 执行钉钉工具 → END
    ├── course_info  → 课程 RAG 查询 → END
    └── chat         → 闲聊节点 → END
```

## 核心改进

| 改进项 | 原方案 | 新方案 |
|-------|-------|-------|
| 意图识别 | LLM 判断 | 规则匹配（关键词） |
| 工具调用 | LLM 自主决定 | 条件路由显式控制 |
| 参数提取 | LLM 提取 | 正则表达式提取 |
| 日期查询 | 易产生幻觉 | 调用工具保证准确 |
| 流程控制 | 黑盒 Agent | 可视化流程图 |

## 支持的功能

1. **时间查询**：现在几点、今天日期、星期几
2. **天气查询**：查询指定城市的实时天气
3. **股票查询**：查询 A 股实时价格
4. **邮件发送**：发送邮件（需配置 SMTP）
5. **钉钉消息**：发送钉钉群消息（需配置 Webhook）
6. **课程信息**：基于 RAG 查询课程知识库
7. **闲聊对话**：日常对话交流

## 安装与运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

创建 `.env` 文件：

```env
HOST=127.0.0.1
PORT=3000
OLLAMA_BASE_URL=http://127.0.0.1:11434
DINGTALK_WEBHOOK=your_webhook_url
SMTP_SERVER=smtp.qq.com
SMTP_PORT=587
SMTP_USERNAME=your_email
SMTP_PASSWORD=your_password
FROM_EMAIL=your_email
```

### 3. 运行服务

```bash
python app.py
```

访问 http://127.0.0.1:3000 即可使用。

## 技术栈

- **LangGraph**：流程编排框架
- **LangChain**：LLM 应用框架
- **Flask**：Web 服务框架
- **Ollama**：本地 LLM 运行时
- **Edge-TTS**：语音合成
- **Chroma**：向量数据库（RAG）

## 相关项目

- `ai-agent/`：原始 Agent 版本（LLM 自主决策）
- `smart_return_system/`：智能退货助手示例

## License

MIT
