from __future__ import annotations

from typing import Dict, List

import httpx

from config import settings


async def chat_with_dbllm(
    messages: List[Dict[str, str]],
    temperature: float = 0.7,
    max_tokens: int = 1024,
) -> str:
    """
    Send messages to dbllm and return the assistant response.
    Credentials (API key, endpoint URL, model name) are read from settings/.env.
    """
    if not settings.DBLLM_API_URL or not settings.DBLLM_API_KEY:
        return (
            "AI Coach is not configured yet. Please ask your administrator "
            "to set DBLLM_API_URL, DBLLM_API_KEY, and DBLLM_MODEL_NAME in the .env file."
        )

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            settings.DBLLM_API_URL,
            headers={
                "Authorization": f"Bearer {settings.DBLLM_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.DBLLM_MODEL_NAME,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
