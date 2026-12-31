"""Configuration for live answer generation only."""

import os

from dotenv import dotenv_values

from .dataset import RETRIEVAL_DIR

MODEL = "deepseek/deepseek-v4.1-flash"
CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"


def api_key():
    key = os.getenv("OPENROUTER_API_KEY")
    for directory in (RETRIEVAL_DIR, RETRIEVAL_DIR.parent / "integration"):
        if key and key.strip():
            break
        key = dotenv_values(directory / ".env", interpolate=False).get(
            "OPENROUTER_API_KEY"
        )
    if not key or not key.strip():
        raise ValueError("Set OPENROUTER_API_KEY in retrieval/.env or the environment")
    return key.strip()
