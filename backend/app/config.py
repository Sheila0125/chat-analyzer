import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@lru_cache
def get_settings() -> dict:
    cors_raw = os.getenv("CORS_ORIGINS", "http://localhost:5173")
    return {
        "llm_api_key": os.getenv("LLM_API_KEY", ""),
        "llm_base_url": os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
        "llm_model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
        "max_upload_size_mb": int(os.getenv("MAX_UPLOAD_SIZE_MB", "20")),
        "cors_origins": [origin.strip() for origin in cors_raw.split(",") if origin.strip()],
    }
