"""Generation adapters for development and OpenAI-compatible local runtimes."""
import json

import httpx

from .config import settings
from .schemas import GenerateRequest


def build_prompt(req: GenerateRequest, condition) -> str:
    """Build the proposed, versioned prompt for one ablation condition.

    The experimental outcomes concern participants' behavior and experience.
    Generated candidate quality is not the primary study outcome.
    """
    lines = []
    if condition.rich_context and req.task_context:
        lines.append("Study/task context: " + req.task_context)
    lines.extend([
        "Item: " + req.item_text,
        "Scale: " + req.scale_labels,
        "Participant rating: " + str(req.rating),
    ])
    if condition.behavior_notes and req.behavior_notes:
        lines.append("Observed/scenario behavior notes: " + req.behavior_notes)
    if req.self_input:
        lines.append("Participant's own explanation: " + req.self_input)
    if req.chosen_rationales:
        lines.append("Previously selected: " + " | ".join(req.chosen_rationales))
    if req.rejected_rationales:
        lines.append("Previously rejected; avoid repetition: " + " | ".join(req.rejected_rationales))

    if condition.prioritize_self_input:
        lines.append(
            "Prioritize and build on the participant's own explanation when present. "
            "Do not invent experiences or claim the participant said something they did not say."
        )
    else:
        lines.append(
            "Treat the participant's own explanation as ordinary context, without an explicit "
            "instruction to prioritize it. Do not invent experiences."
        )

    lines.extend([
        "Generate exactly three short, distinct, optional rationale candidates.",
        "Use neutral language; do not systematically steer toward positive or negative ratings.",
        "Return only JSON with a key named rationales containing exactly three strings.",
    ])
    return chr(10).join(lines)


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
    return values, {
        "provider": "openai_compatible_runtime",
        "model": settings.llm_model,
        "study_data_eligible": False,
    }
