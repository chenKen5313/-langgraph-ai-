"""AI Agent数字人 - LangGraph改造版本"""

import asyncio
import json
import os
import re
from pathlib import Path

import edge_tts
from flask import Flask, Response, jsonify, request, send_from_directory
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

from src.graph import build_graph

load_dotenv()

# ── 全局配置 ────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
RESOURCES_DIR = BASE_DIR / "resources"

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "3000"))
EDGE_TTS_RATE = os.environ.get("EDGE_TTS_RATE", "+0%")
EDGE_TTS_VOLUME = os.environ.get("EDGE_TTS_VOLUME", "+0%")
EDGE_TTS_PITCH = os.environ.get("EDGE_TTS_PITCH", "+0Hz")

LANGUAGE_TTS_VOICES = {
    "zh-CN": os.environ.get("EDGE_VOICE_ZH_CN", "zh-CN-XiaoxiaoNeural"),
    "zh-HK": os.environ.get("EDGE_VOICE_ZH_HK", "zh-HK-HiuGaaiNeural"),
    "zh-TW": os.environ.get("EDGE_VOICE_ZH_TW", "zh-TW-HsiaoYuNeural"),
    "en-US": os.environ.get("EDGE_VOICE_EN_US", "en-US-JennyNeural"),
    "en-GB": os.environ.get("EDGE_VOICE_EN_GB", "en-GB-SoniaNeural"),
    "en-AU": os.environ.get("EDGE_VOICE_EN_AU", "en-AU-NatashaNeural"),
    "ja-JP": os.environ.get("EDGE_VOICE_JA_JP", "ja-JP-NanamiNeural"),
    "ko-KR": os.environ.get("EDGE_VOICE_KO_KR", "ko-KR-SunHiNeural"),
    "fr-FR": os.environ.get("EDGE_VOICE_FR_FR", "fr-FR-DeniseNeural"),
    "de-DE": os.environ.get("EDGE_VOICE_DE_DE", "de-DE-KatjaNeural"),
    "es-ES": os.environ.get("EDGE_VOICE_ES_ES", "es-ES-ElviraNeural"),
    "pt-BR": os.environ.get("EDGE_VOICE_PT_BR", "pt-BR-FranciscaNeural"),
    "it-IT": os.environ.get("EDGE_VOICE_IT_IT", "it-IT-ElsaNeural"),
    "ru-RU": os.environ.get("EDGE_VOICE_RU_RU", "ru-RU-SvetlanaNeural"),
}

# ── LangGraph 流程初始化 ────────────────────────────────────────
app_graph = build_graph()

# ── Flask 应用 ──────────────────────────────────────────────────
app = Flask(__name__, static_folder="public")


def strip_think_tags(text: str) -> str:
    """移除模型返回中的 <think>...</think> 标签。"""
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL).strip()


@app.post("/api/chat")
def api_chat() -> Response:
    """聊天 API：接收用户消息，通过 LangGraph 处理后返回回复。"""
    try:
        body = request.get_json(silent=True) or {}
        messages = body.get("messages") if isinstance(body.get("messages"), list) else []
        session_id = body.get("session_id") or "default"

        # 提取最新的用户消息
        user_input = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_input = str(msg.get("content", "")).strip()
                break

        if not user_input:
            return jsonify({"reply": "请输入您的问题。"})

        # 构建初始状态
        history = [HumanMessage(content=user_input)]
        
        state = {
            "messages": history,
            "user_query": user_input,
        }

        # 执行 LangGraph 流程
        result = app_graph.invoke(state)

        # 提取最终回复
        reply = result.get("final_reply", "")
        
        if not reply:
            # 尝试从消息历史中获取回复
            final_messages = result.get("messages", [])
            if final_messages:
                last_msg = final_messages[-1]
                if hasattr(last_msg, "content"):
                    reply = last_msg.content
                elif isinstance(last_msg, dict):
                    reply = last_msg.get("content", "")

        reply = strip_think_tags(reply)

        return jsonify({"reply": reply or "抱歉，我暂时无法回答。"})

    except Exception as error:
        return jsonify({"error": "INTERNAL_ERROR", "message": str(error)}), 500


# ── TTS 语音合成接口 ─────────────────────────────────
async def generate_speech(text: str, voice: str) -> bytes:
    communicate = edge_tts.Communicate(
        text,
        voice,
        rate=EDGE_TTS_RATE,
        volume=EDGE_TTS_VOLUME,
        pitch=EDGE_TTS_PITCH,
    )
    chunks = []
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio":
            chunks.append(chunk["data"])
    return b"".join(chunks)


@app.post("/api/tts")
def api_tts() -> Response:
    try:
        body = request.get_json(silent=True) or {}
        text = body.get("text", "")
        language = body.get("language", "zh-CN")
        voice = LANGUAGE_TTS_VOICES.get(language, LANGUAGE_TTS_VOICES["zh-CN"])

        if not text:
            return jsonify({"error": "TEXT_REQUIRED", "message": "Text is required."}), 400

        audio_data = asyncio.run(generate_speech(text, voice))
        return Response(audio_data, mimetype="audio/mpeg")
    except Exception as error:
        return jsonify({"error": "TTS_ERROR", "message": str(error)}), 500


@app.get("/api/tts-status")
def api_tts_status() -> Response:
    return jsonify({"ready": True, "voice": "Microsoft Edge-TTS"})


@app.get("/")
def index() -> Response:
    return send_from_directory(PUBLIC_DIR, "index.html")


@app.get("/resources/<path:filename>")
def resources(filename: str) -> Response:
    return send_from_directory(RESOURCES_DIR, filename)


@app.get("/<path:filename>")
def public_files(filename: str) -> Response:
    return send_from_directory(PUBLIC_DIR, filename)


if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=False)