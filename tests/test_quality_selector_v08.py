
"""Regression tests for deterministic v0.8 concept selection."""

import pytest

from lecture_slide_generator.planner_v07 import (
    TeachingUnit,
    InsufficientContentError,
)
from lecture_slide_generator.quality_selector_v08 import (
    is_presentation_instruction,
    select_teaching_units,
)


def unit(number, source="S1", points=None):
    return TeachingUnit(
        title=f"Concept {number}",
        objective=f"Understand educational concept {number}",
        points=tuple(points or [
            f"Explanation of distinct concept {number}.",
            f"Example illustrating educational concept {number}.",
        ]),
        source_id=source,
        source_page=1,
        category="definition",
        evidence=f"Supporting passage for concept {number}.",
    )


def test_selects_exact_content_count():
    units = [unit(i) for i in range(1, 11)]

    chosen = select_teaching_units(units, ["S1"], 6)

    assert len(chosen) == 5
    assert len({u.title for u in chosen}) == 5


def test_preserves_all_document_sources():
    units = [
        unit(1, "S1"),
        unit(2, "S1"),
        unit(3, "S2"),
        unit(4, "S3"),
        unit(5, "S3"),
    ]

    chosen = select_teaching_units(
        units, ["S1", "S2", "S3"], 4
    )

    assert len(chosen) == 3
    assert {u.source_id for u in chosen} == {
        "S1", "S2", "S3"
    }


def test_filters_presentation_instructions():
    instruction = unit(
        10,
        points=["Include evaluation metrics in the presentation."],
    )

    valid = unit(1)

    assert is_presentation_instruction(instruction)
    assert not is_presentation_instruction(valid)

    chosen = select_teaching_units(
        [instruction, valid], ["S1"], 2
    )

    assert [u.title for u in chosen] == ["Concept 1"]


def test_insufficient_distinct_units():
    units = [unit(1), unit(2)]

    with pytest.raises(InsufficientContentError):
        select_teaching_units(units, ["S1"], 5)


def test_missing_source_is_rejected():
    units = [unit(1, "S1"), unit(2, "S1")]

    with pytest.raises(ValueError, match="do not cover every PDF"):
        select_teaching_units(units, ["S1", "S2"], 3)
