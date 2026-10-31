"""Minimal Ollama JSON chat client, using the project httpx dependency."""
from __future__ import annotations
import json
import os
from typing import Any
import httpx

class OllamaClient:
    def __init__(self, model: str | None = None, base_url: str | None = None, timeout: float = 120.0):
        self.model = model or os.getenv("SYNTHETIC_LLM_MODEL", "qwen2.5:7b")
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")).rstrip("/")
        self.timeout = timeout

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        response = httpx.post(
            f"{self.base_url}/api/chat",
            json={"model": self.model, "stream": False, "format": "json",
                  "options": {"temperature": 0.7},
                  "messages": [{"role": "system", "content": system_prompt},
                               {"role": "user", "content": user_prompt}]},
            timeout=self.timeout,
        )
        response.raise_for_status()
        parsed = json.loads(response.json().get("message", {}).get("content", ""))
        if not isinstance(parsed, dict):
            raise ValueError("LLM response must be a JSON object")
        return parsed
