"""Counterbalanced one-condition-per-item schedules for five-trial sessions."""

from __future__ import annotations

from hashlib import sha256

CONDITION_CODES = ("A0", "A1", "A2", "A3", "A4")
ITEM_IDS = ("Q1", "Q2", "Q3", "Q4", "Q5")
_BASE_ORDER = (0, 1, 4, 2, 3)


def build_williams_sequences() -> tuple[tuple[str, ...], ...]:
    """Return ten Williams-style orders, balanced for position and first-order carryover."""
    rotations = [
        tuple((value + offset) % len(CONDITION_CODES) for value in _BASE_ORDER)
        for offset in range(len(CONDITION_CODES))
    ]
    rows = rotations + [tuple(reversed(row)) for row in rotations]
    return tuple(tuple(CONDITION_CODES[index] for index in row) for row in rows)


WILLIAMS_SEQUENCES = build_williams_sequences()


def _stable_tiebreak(participant_code: str, group: str, candidate: int) -> str:
    return sha256(f"{participant_code}:{group}:{candidate}".encode()).hexdigest()


def build_schedule(sequence_index: int, item_rotation: int) -> list[dict[str, object]]:
    """Pair every condition with one item, using an independently rotated item mapping."""
    if not 0 <= sequence_index < len(WILLIAMS_SEQUENCES):
        raise ValueError(
            f"sequence_index must be between 0 and {len(WILLIAMS_SEQUENCES) - 1}"
        )
    if not 0 <= item_rotation < len(ITEM_IDS):
        raise ValueError(f"item_rotation must be between 0 and {len(ITEM_IDS) - 1}")

    schedule = []
    order = WILLIAMS_SEQUENCES[sequence_index]
    condition_index = {code: index for index, code in enumerate(CONDITION_CODES)}
    for position, code in enumerate(order):
        item_id = ITEM_IDS[(condition_index[code] + item_rotation) % len(ITEM_IDS)]
        schedule.append(
            {
                "position": position,
                "condition_code": code,
                "item_id": item_id,
            }
        )
    return schedule


def choose_least_used_index(
    counts: dict[int, int], size: int, participant_code: str, group: str
) -> int:
    """Balance schedule dimensions marginally, with a stable tie-break for reproducibility."""
    minimum = min(counts.get(index, 0) for index in range(size))
    candidates = [index for index in range(size) if counts.get(index, 0) == minimum]
    return min(
        candidates, key=lambda index: _stable_tiebreak(participant_code, group, index)
    )
