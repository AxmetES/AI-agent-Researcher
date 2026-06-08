# model_client.py
import asyncio

import httpx

from config import settings

OLLAMA_URL = "http://localhost:11434/api/chat"


async def call_model_async(messages: list, tools: list = None) -> dict:
    payload = {
        "model": settings.model,
        "messages": messages,
        "stream": False
    }

    if tools:
        payload["tools"] = tools

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(OLLAMA_URL, json=payload)
        data = response.json()
        return data["message"]


asyncio.run(call_model_async([]))