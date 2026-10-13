import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_path: str = os.getenv("RATIONALIZER_DB", "data/study.sqlite3")
    generator: str = os.getenv("RATIONALIZER_GENERATOR", "mock")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "http://127.0.0.1:8001/v1")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "REPLACE_WITH_VALIDATED_LOCAL_MODEL_ID")


settings = Settings()
