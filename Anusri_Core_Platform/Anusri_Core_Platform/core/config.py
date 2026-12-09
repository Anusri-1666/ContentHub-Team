import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "GenAI Content Transformation"


def get_settings():
    key = os.getenv("LLM_API_KEY", "").strip()

    demo = (
        os.getenv("DEMO_MODE", "true").lower()
        in ("1", "true", "yes", "on")
        or not key
    )

    return {
        "provider": os.getenv("AI_PROVIDER", "openai-compatible"),
        "api_key": key,
        "model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
        "api_base": os.getenv(
            "LLM_API_BASE",
            "https://api.openai.com/v1"
        ),
        "demo_mode": demo
    }