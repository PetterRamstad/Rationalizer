"""Generation adapters: mock for development, Ollama local API, or OpenAI-compatible local runtime."""

import json

import httpx

from .config import settings
from .schemas import GenerateRequest


GENERATOR_PROMPT_VERSION = "evidence-grounding-v2"


def build_prompt(req: GenerateRequest, condition) -> str:
    """Build condition-aware instructions while keeping the participant's rating central."""
    lines = [
        "Task: propose optional first-person explanations that the participant may select or edit.",
        "Treat the rating as agreement with the exact item, using the supplied scale labels. "
        "Every candidate must be consistent with the stated rating; do not turn the rating "
        "into a generic judgement of mood or overall satisfaction.",
        "Use only facts supplied below. Do not invent actions, interface details, preferences, "
        "feelings, motives, outcomes, or causes. Do not claim to know the participant's reason "
        "unless they supplied it. Treat interface options and displayed information as features "
        "of the page, not proof that the participant read, understood, used, or benefited from them. "
        "A recorded click or opening event supports only that recorded interaction; it does not "
        "prove a successful update, submission, transaction, or downstream outcome. Use task "
        "context and behavior details only when they are actually present in this condition's prompt.",
    ]

    if condition.rich_context and req.task_context:
        lines.append(
            "Study/task context (use only as supporting evidence): " + req.task_context
        )
    lines.extend(
        [
            "Item being rated: " + req.item_text,
            "Scale: " + req.scale_labels,
            "Participant rating: " + str(req.rating),
        ]
    )

    if condition.behavior_notes and req.behavior_notes:
        lines.append(
            "Observed interaction summary (only these actions are known): "
            + req.behavior_notes
        )

    self_input = req.self_input.strip()
    if self_input:
        lines.append("Participant's own explanation: " + self_input)
        if condition.prioritize_self_input:
            lines.append(
                "Give explicit priority to the participant's own explanation when present. Treat it as the "
                "primary anchor and preserve its central meaning and stance in all three candidates. "
                "Other supplied "
                "evidence may clarify it, but must not replace it or add unsupported reasons."
            )
            lines.append(
                "Candidate roles: (1) a concise, faithful clarification of the participant's "
                "explanation; (2) connect that explanation to a specific supplied task/context/action "
                "detail only when the connection is supported; (3) offer a genuinely different "
                "wording or a modest nuance that still preserves the participant's meaning and rating."
            )
        else:
            lines.append(
                "Treat the participant's own explanation as ordinary context, without an explicit instruction "
                "to prioritize it. It is one source of evidence, not the automatically dominant source. "
                "Consider it alongside the item and any "
                "available task/context/action evidence; do not ignore it when relevant or contradict it."
            )
            lines.append(
                "Candidate roles: create three distinct explanations from the supplied evidence. "
                "Vary the emphasis across the participant's explanation, a supported task/context/action "
                "detail, and a cautious nuance where evidence permits, without assigning special priority "
                "to any one source."
            )
    else:
        lines.append(
            "The participant has not supplied their own explanation. Do not imply that they said "
            "anything or infer a personal motive. Offer cautious, optional first-person formulations "
            "grounded only in the item and any context or actions actually supplied."
        )
        lines.append(
            "Candidate roles: (1) a conservative explanation tied to the rated item; "
            "(2) a different angle grounded in a specific supplied task/context/action detail, if one "
            "exists; (3) a qualified alternative consistent with the rating. If evidence is sparse, "
            "keep the wording broad rather than inventing details."
        )

    if req.chosen_rationales:
        lines.append(
            "Previously selected candidates (avoid repeating their wording): "
            + " | ".join(req.chosen_rationales)
        )
    if req.rejected_rationales:
        lines.append(
            "Previously rejected candidates (do not repeat or lightly paraphrase them): "
            + " | ".join(req.rejected_rationales)
        )

    lines.extend(
        [
            "Generate exactly three short, distinct, optional rationale candidates.",
            "Quality requirements:",
            "- Return exactly three candidates that differ in meaning or emphasis, not just synonyms.",
            "- Write each in first person, as a sentence the participant could keep or edit.",
            "- Keep each candidate concise, usually about 8–25 words.",
            "- Avoid generic filler such as 'my overall impression' or 'a combination of strengths and limitations' "
            "unless the supplied evidence specifically supports it.",
            "- Do not persuade the participant to change the rating, add new information, or systematically "
            "make explanations more positive or more negative.",
            "Return only valid JSON with a key named 'rationales' containing exactly three non-empty strings.",
        ]
    )
    return chr(10).join(lines)


def mock_generate(req: GenerateRequest) -> list[str]:
    """Deterministic mock output for interface tests only; never use for study data."""
    direction = (
        "positive"
        if req.rating >= 5
        else ("negative" if req.rating <= 3 else "mixed or neutral")
    )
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
    if (
        not isinstance(values, list)
        or len(values) != 3
        or not all(isinstance(value, str) and value.strip() for value in values)
    ):
        raise ValueError("Generator must return exactly three non-empty strings.")
    return [value.strip() for value in values]


async def generate(req: GenerateRequest, condition):
    if settings.generator == "mock":
        return mock_generate(req), {
            "provider": "mock",
            "model": "mock-v1",
            "study_data_eligible": False,
        }

    prompt = build_prompt(req, condition)
    if settings.generator == "ollama":
        if not settings.ollama_model or settings.ollama_model.startswith("REPLACE_"):
            raise RuntimeError(
                "Set OLLAMA_MODEL to an installed Llama model name before using Ollama."
            )
        body = {
            "model": settings.ollama_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You carefully follow the user's generation instructions. "
                        "Ground every suggestion in the supplied evidence and return valid JSON only."
                    ),
                },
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
                {
                    "role": "system",
                    "content": (
                        "You carefully follow the user's generation instructions. "
                        "Ground every suggestion in the supplied evidence and return valid JSON only."
                    ),
                },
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
        content = (
            response.json()
            .get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        values = parse_rationales(content)
        return values, {
            "provider": "openai_compatible_local_runtime",
            "model": settings.llm_model,
            "study_data_eligible": False,
        }

    raise RuntimeError(f"Unsupported generator mode: {settings.generator}")
