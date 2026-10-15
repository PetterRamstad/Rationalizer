"""Generation adapters: mock for development, Ollama local API, or OpenAI-compatible local runtime."""
import json

import httpx

from .config import settings
from .schemas import GenerateRequest


def build_prompt(req: GenerateRequest, condition) -> str:
    """Versioned prompt for one condition; user outcomes remain the study focus."""
    lines = []
    if condition.rich_context and req.task_context:
        lines.append("Study/task context: " + req.task_context)
    lines.extend([
        "Item: " + req.item_text,
        "Scale: " + req.scale_labels,
        "Participant rating: " + str(req.rating),
    ])
    if condition.behavior_notes and req.behavior_notes:
        lines.append("Observed interaction summary: " + req.behavior_notes)
    if req.self_input.strip():
        lines.append("Participant's own explanation: " + req.self_input)
    if req.chosen_rationales:
        lines.append("Previously selected: " + " | ".join(req.chosen_rationales))
    if req.rejected_rationales:
        lines.append("Previously not selected; avoid repetition: " + " | ".join(req.rejected_rationales))

    if condition.prioritize_self_input:
        lines.append(
            "Give explicit priority to the participant's own explanation when present. "
            "Build on it without inventing experiences or attributing claims not supplied."
        )
    else:
        lines.append(
            "Treat the participant's own explanation as ordinary context, without an explicit "
            "instruction to prioritize it. Do not invent experiences."
        )

    lines.extend([
        "Generate exactly three short, distinct, optional rationale candidates.",
        "Use neutral language; do not systematically steer toward positive or negative ratings.",
        "Return JSON with a key named rationales containing exactly three strings.",
    ])
    return chr(10).join(lines)


def mock_generate(req: GenerateRequest) -> list[str]:
    """Deterministic mock output for interface tests only; never use for study data."""
    direction = "positive" if req.rating >= 5 else ("negative" if req.rating <= 3 else "mixed or neutral")
    return [
        f"My {direction} rating reflects how the task felt to me.",
        "The way the task worked influenced my overall impression.",
        "My rating reflects a combination of the experience's strengths and limitations.",
    ]


def parse_rationales(content: str) -> list[str]:
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("The selected model did not return valid JSON.") from exc
    if not isinstance(parsed, dict):
        raise ValueError("Generator must return a JSON object with a rationales list.")
    values = parsed.get("rationales", [])
    if not isinstance(values, list) or len(values) != 3 or not all(
        isinstance(value, str) and value.strip() for value in values
    ):
        raise ValueError("Generator must return exactly three non-empty strings.")
    return [value.strip() for value in values]


async def generate(req: GenerateRequest, condition):
    if settings.generator == "mock":
        return mock_generate(req), {
            "provider": "mock", "model": "mock-v1", "study_data_eligible": False
        }

    prompt = build_prompt(req, condition)
    if settings.generator == "ollama":
        if not settings.ollama_model or settings.ollama_model.startswith("REPLACE_"):
            raise RuntimeError("Set OLLAMA_MODEL to an installed Llama model name before using Ollama.")
        body = {
            "model": settings.ollama_model,
            "messages": [
                {"role": "system", "content": "You generate optional, neutral rationale candidates for a local research prototype."},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.2},
        }
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                settings.ollama_base_url.rstrip("/") + "/api/chat",
                json=body,
            )
            response.raise_for_status()
        response_payload = response.json()
        reported_model = response_payload.get("model")
        if reported_model != settings.ollama_model:
            raise RuntimeError(
                f"Ollama returned model {reported_model!r}, expected exact tag {settings.ollama_model!r}."
            )
        content = response_payload.get("message", {}).get("content", "")
        values = parse_rationales(content)
        return values, {
            "provider": "ollama",
            "model": settings.ollama_model,
            "study_data_eligible": False,
        }

    if settings.generator == "openai_compatible":
        if not settings.llm_base_url or not settings.llm_model:
            raise RuntimeError("Configure LLM_BASE_URL and LLM_MODEL.")
        body = {
            "model": settings.llm_model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": "Generate optional, neutral rationale candidates for a research prototype."},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
        }
        headers = {}
        if settings.llm_api_key:
            headers["Authorization"] = f"Bearer {settings.llm_api_key}"
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                settings.llm_base_url.rstrip("/") + "/chat/completions",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
        content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "")
        values = parse_rationales(content)
        return values, {
            "provider": "openai_compatible_local_runtime",
            "model": settings.llm_model,
            "study_data_eligible": False,
        }

    raise RuntimeError(f"Unsupported generator mode: {settings.generator}")
