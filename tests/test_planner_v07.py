
"""Tests for the standalone v0.7 lecture planner."""

import pytest

from lecture_slide_generator.planner_v07 import (
    InsufficientContentError,
    TeachingUnit,
    deduplicate_units,
    plan_slides,
)


def make_unit(index, category="mechanism"):
    return TeachingUnit(
        title=f"Concept {index}",
        objective=f"Understand concept {index}",
        points=(
            f"Definition of concept {index}",
            f"Example demonstrating concept {index}",
        ),
        source_id=f"Lecture_{(index % 3) + 1}.pdf",
        source_page=1,
        category=category,
        evidence=f"Source passage supporting concept {index}",
    )


def test_exactly_ten_slides():
    units = [make_unit(i) for i in range(9)]
    result = plan_slides(units, "AI Lecture", 10)

    assert result["actual_slides"] == 10
    assert len(result["slides"]) == 10


def test_no_silent_reduction():
    units = [make_unit(i) for i in range(3)]

    with pytest.raises(InsufficientContentError):
        plan_slides(units, "AI Lecture", 10)


def test_duplicate_removal():
    original = make_unit(1)

    duplicate = TeachingUnit(
        title="Different title",
        objective="Similar objective",
        points=original.points,
        source_id="Another_Lecture.pdf",
        source_page=2,
        category="mechanism",
        evidence="Another supporting passage",
    )

    assert len(deduplicate_units([original, duplicate])) == 1


def test_teaching_order():
    units = [
        make_unit(1, "ethics"),
        make_unit(2, "application"),
        make_unit(3, "definition"),
    ]

    result = plan_slides(units, "AI Lecture", 4)

    assert [
        slide["type"] for slide in result["slides"][1:]
    ] == ["definition", "application", "ethics"]


def test_source_evidence_preserved():
    result = plan_slides([make_unit(1)], "AI Lecture", 2)

    source = result["slides"][1]["sources"][0]

    assert source["document"] == "Lecture_2.pdf"
    assert source["page"] == 1
    assert source["evidence"]


def test_invalid_slide_count():
    with pytest.raises(ValueError):
        plan_slides([make_unit(1)], "AI Lecture", 61)
