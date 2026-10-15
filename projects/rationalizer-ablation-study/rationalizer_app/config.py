import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_path: str = os.getenv("RATIONALIZER_DB", "data/study.sqlite3")
    # The mock provider remains the safe default for synthetic development tests.
    generator: str = os.getenv("RATIONALIZER_GENERATOR", "mock").lower()
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    # Kept as an optional adapter for compatible local inference servers.
    llm_base_url: str = os.getenv("LLM_BASE_URL", "http://127.0.0.1:8001/v1")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "")
    # Admin access is disabled unless all three values are explicitly configured.
    admin_username: str = os.getenv("RATIONALIZER_ADMIN_USERNAME", "")
    admin_password: str = os.getenv("RATIONALIZER_ADMIN_PASSWORD", "")
    admin_session_secret: str = os.getenv("RATIONALIZER_ADMIN_SESSION_SECRET", "")


settings = Settings()
