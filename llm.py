import os
import requests
from .config import settings

OPENROUTER_API_KEY = settings.OPENROUTER_API_KEY
MODEL = settings.OPENROUTER_MODEL

if not OPENROUTER_API_KEY:
    print("⚠️ OPENROUTER_API_KEY not set. LLM requests will fail.")

def query_llm(prompt: str, max_tokens: int = 200) -> str:
    """
    Query Openrouter LLM with a prompt.
    """
    if not OPENROUTER_API_KEY:
        return "LLM API key not configured."

    url = f"https://api.openrouter.ai/v1/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "max_tokens": max_tokens,
        "temperature": 0.7
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data.get("choices", [{}])[0].get("text", "")
    except Exception as e:
        print("LLM request failed:", e)
        return "LLM request failed."
