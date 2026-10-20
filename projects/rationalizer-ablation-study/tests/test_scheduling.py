from collections import Counter

from rationalizer_app.scheduling import (
    CONDITION_CODES,
    ITEM_IDS,
    WILLIAMS_SEQUENCES,
    build_schedule,
)


def test_all_williams_sequences_contain_every_condition_once():
    assert len(WILLIAMS_SEQUENCES) == 10
    for sequence in WILLIAMS_SEQUENCES:
        assert len(sequence) == 5
        assert set(sequence) == set(CONDITION_CODES)


def test_conditions_are_balanced_across_positions():
    position_counts = {code: Counter() for code in CONDITION_CODES}
    for sequence in WILLIAMS_SEQUENCES:
        for position, code in enumerate(sequence):
            position_counts[code][position] += 1
    for code in CONDITION_CODES:
        assert [position_counts[code][i] for i in range(5)] == [2, 2, 2, 2, 2]


def test_first_order_condition_pairs_are_balanced():
    pair_counts = Counter()
    for sequence in WILLIAMS_SEQUENCES:
        for left, right in zip(sequence, sequence[1:]):
            pair_counts[(left, right)] += 1
    for left in CONDITION_CODES:
        for right in CONDITION_CODES:
            if left != right:
                assert pair_counts[(left, right)] == 2


def test_each_participant_schedule_has_five_unique_items_and_conditions():
    for sequence_index in range(10):
        for rotation in range(5):
            schedule = build_schedule(sequence_index, rotation)
            assert len(schedule) == 5
            assert {trial["condition_code"] for trial in schedule} == set(
                CONDITION_CODES
            )
            assert {trial["item_id"] for trial in schedule} == set(ITEM_IDS)
            assert [trial["position"] for trial in schedule] == list(range(5))


def test_item_condition_mapping_rotates_fairly():
    for condition in CONDITION_CODES:
        assigned_items = set()
        for rotation in range(5):
            schedule = build_schedule(0, rotation)
            found = next(
                trial["item_id"]
                for trial in schedule
                if trial["condition_code"] == condition
            )
            assigned_items.add(found)
        assert assigned_items == set(ITEM_IDS)
