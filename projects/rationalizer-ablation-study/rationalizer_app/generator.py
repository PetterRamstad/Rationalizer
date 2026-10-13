"""Generation adapters for development and OpenAI-compatible local runtimes."""
import json

import httpx

from .config import settings
from .schemas import GenerateRequest


def build_prompt(req: GenerateRequest, condition) -> str:
    """Build the proposed prompt operationalization for the frozen condition."""
    context = f"Study/task context: {req.task_context}
" if condition.rich_context else ""
    context += f"Item: {req.item_text}
Scale: {req.scale_labels}
Rating: {req.rating}
"
    behavior = f"Observed behavior notes: {req.behavior_notes}
" if condition.behavior_notes and req.behavior_notes else ""
    own = f"Participant's own explanation: {req.self_input}
" if req.self_input else ""
    history = ""
    if req.chosen_rationales:
        history += "Previously selected: " + " | ".join(req.chosen_rationales) + "
"
    if req.rejected_rationales:
        history += "Previously rejected; avoid repetition: " + " | ".join(req.rejected_rationales) + "
"
    priority = (
        "Prioritize and build on the participant's own explanation without inventing experiences."
        if condition.prioritize_self_input
        else "Treat the participant's own explanation as ordinary context; do not give it special priority."
    )
    return (
        "Generate exactly three short, distinct, neutral, optional rationale candidates. "
        "Do not assume experiences not supplied. Avoid systematically positive or negative framing. "
        "Return only JSON with a key named rationales containing exactly three strings.
"
        + context + behavior + own + history + "Policy: " + priority
    )


def mock_generate(req: GenerateRequest):
    """Deterministic mock output for interface tests only; never study data."""
    direction = "positive" if req.rating >= 5 else ("negative" if req.rating <= 3 else "mixed or neutral")
    return [
        f"My {direction} rating reflects how the task felt to me.",
        "The way the task worked influenced my overall impression.",
        "My rating reflects a combination of the experience's strengths and limitations.",
    ]


async def generate(req: GenerateRequest, condition):
    if settings.generator == "mock":
        return mock_generate(req), {"provider": "mock", "model": "mock-v1", "study_data_eligible": False}
    if settings.generator != "openai_compatible":
        raise RuntimeError("Unsupported generator mode.")
    if not settings.llm_base_url or not settings.llm_model:
        raise RuntimeError("Local model base URL and model ID must be configured.")
    body = {
        "model": settings.llm_model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": "Generate neutral rationale candidates for a research prototype."},
            {"role": "user", "content": build_prompt(req, condition)},
        ],
        "response_format": {"type": "json_object"},
    }
    headers = {}
    if settings.llm_api_key:
        headers["Authorization"] = f"Bearer {settings.llm_api_key}"
    async with httpx.AsyncClient(timeout=45) as client:
        response = await client.post(
            settings.llm_base_url.rstrip("/") + "/chat/completions",
            headers=headers,
            json=body,
        )
        response.raise_for_status()
    data = response.json()
    parsed = json.loads(data["choices"][0]["message"]["content"])
    values = parsed.get("rationales", [])
    if not isinstance(values, list) or len(values) != 3 or not all(isinstance(x, str) for x in values):
        raise ValueError("Generator must return exactly three strings.")
    return values, {"provider": "openai_compatible_local_runtime", "model": settings.llm_model, "study_data_eligible": True}
