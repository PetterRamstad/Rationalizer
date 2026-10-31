"""Reproducible fictional personas for exploratory simulation."""
from __future__ import annotations
import random
from dataclasses import asdict, dataclass

@dataclass(frozen=True)
class Persona:
    participant_id: str
    technology_familiarity: int
    ai_trust: int
    time_pressure: int
    explanation_preference: int
    evaluation_style: str
    response_verbosity: str
    rationale_selectivity: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

def generate_personas(n: int, seed: int = 42) -> list[Persona]:
    """Generate reproducible variety; traits are hypotheses, not demographics."""
    if n < 1:
        raise ValueError("n must be at least 1")
    rng = random.Random(seed)
    styles = ["analytical", "pragmatic", "skeptical", "reflective", "decisive"]
    verbosity = ["concise", "moderate", "detailed"]
    return [Persona(
        participant_id=f"SYN-{i + 1:04d}",
        technology_familiarity=rng.randint(1, 5), ai_trust=rng.randint(1, 5),
        time_pressure=rng.randint(1, 5), explanation_preference=rng.randint(1, 5),
        evaluation_style=styles[i % len(styles)] if i < len(styles) else rng.choice(styles),
        response_verbosity=verbosity[i % len(verbosity)] if i < len(verbosity) else rng.choice(verbosity),
        rationale_selectivity=rng.randint(1, 5),
    ) for i in range(n)]
