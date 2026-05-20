"""课程信息节点 - 使用RAG查询课程知识库"""

import json
from pathlib import Path

from langchain_core.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from src.state import AgentState


class CourseRAG:
    """课程知识库RAG系统"""
    
    def __init__(self):
        self.rag_chain = None
        self.base_dir = Path(__file__).resolve().parents[2]
    
    def init_rag(self):
        """初始化RAG链"""
        if self.rag_chain is not None:
            return
        
        course_md_path = self.base_dir / "《智能应用系统设计》课程介绍.md"
        
        if not course_md_path.exists():
            print(f"[RAG] 课程介绍文件不存在: {course_md_path}")
            return
        
        md_text = course_md_path.read_text(encoding="utf-8")
        
        header_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=[
                ("#", "h1"),
                ("##", "h2"),
                ("###", "h3"),
            ],
            strip_headers=False
        )
        header_splits = header_splitter.split_text(md_text)
        
        char_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "，", " ", ""]
        )
        splits = char_splitter.split_documents(header_splits)
        
        embeddings = OllamaEmbeddings(
            model="qwen3-embedding:0.6b",
            base_url="http://127.0.0.1:11434"
        )
        vectorstore = Chroma.from_documents(documents=splits, embedding=embeddings)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 6})
        
        def format_docs(docs):
            return "\n\n---\n\n".join(
                f"[来源：{doc.metadata}]\n{doc.page_content}" for doc in docs
            )
        
        rag_prompt = """你是一个课程信息助手。请严格根据下方【参考资料】回答用户问题。

规则：
- 只能使用【参考资料】中出现的信息
- 如果资料中没有明确答案，请回答"根据已有资料无法确认"
- 不要编造或推测任何数字、名称

【参考资料】
{context}

【用户问题】
{question}

【回答】"""
        
        llm = ChatOllama(
            model="qwen3:0.6b",
            base_url="http://127.0.0.1:11434",
            temperature=0,
        )
        
        self.rag_chain = (
            {
                "context": retriever | RunnableLambda(format_docs),
                "question": RunnablePassthrough()
            }
            | rag_prompt
            | llm
            | StrOutputParser()
        )
        
        print(f"[RAG] 课程知识库加载完成，共 {len(splits)} 个文档块")
    
    def query(self, question: str) -> str:
        """查询课程信息"""
        if self.rag_chain is None:
            self.init_rag()
        
        if self.rag_chain is None:
            return "抱歉，课程知识库暂时不可用。"
        
        try:
            return self.rag_chain.invoke(question)
        except Exception as e:
            print(f"[RAG] 问答错误: {e}")
            return "抱歉，RAG检索过程中出现错误。"


course_rag = CourseRAG()


def course_info_node(state: AgentState) -> dict:
    """课程信息查询节点"""
    user_query = state.get("user_query", "").strip()
    answer = course_rag.query(user_query)
    
    return {
        "final_reply": answer,
        "messages": [AIMessage(content=answer)],
    }