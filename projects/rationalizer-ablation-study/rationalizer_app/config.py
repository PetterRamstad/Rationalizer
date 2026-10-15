import logging
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


logger = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _load_environment(project_root: Path = PROJECT_ROOT) -> str | None:
    """Load .env, falling back to .env.example without overriding shell variables."""
    env_path = project_root / ".env"
    example_path = project_root / ".env.example"

    if env_path.is_file():
        load_dotenv(dotenv_path=env_path, override=False)
        logger.info("Loaded local configuration from %s", env_path)
        return ".env"

    if example_path.is_file():
        load_dotenv(dotenv_path=example_path, override=False)
        logger.warning(
            "No .env file found at %s. The application did NOT use .env; "
            "it is falling back to .env.example. This template defaults to "
            "the mock generator. Copy .env.example to .env and edit it for "
            "your local configuration.",
            env_path,
        )
        return ".env.example"

    logger.warning(
        "Neither .env nor .env.example was found in %s. "
        "Using existing process environment variables and built-in defaults.",
        project_root,
    )
    return None


ENV_CONFIG_SOURCE = _load_environment()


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
