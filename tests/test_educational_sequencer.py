
from copy import deepcopy

import pytest

from lecture_slide_generator.educational_sequencer import (
    sequence_slides,
)


def make_slides():
    return [
        {"number": 1, "title": "Lecture", "type": "title"},
        {"number": 2, "title": "Overfitting", "sources": ["PDF"]},
        {"number": 3, "title": "Model Training", "sources": ["PDF"]},
        {"number": 4, "title": "Definitions", "sources": ["PDF"]},
    ]


def test_prerequisites_are_respected():
    slides = make_slides()

    result = sequence_slides(
        slides,
        {
            "Overfitting": ["Model Training"],
            "Model Training": ["Definitions"],
        },
    )

    assert [s["title"] for s in result] == [
        "Lecture",
        "Definitions",
        "Model Training",
        "Overfitting",
    ]


def test_slide_count_and_sources_preserved():
    slides = make_slides()
    original = deepcopy(slides)

    result = sequence_slides(
        slides,
        {"Overfitting": ["Model Training"]},
    )

    assert len(result) == len(original)
    assert slides == original

    assert sorted(
        s["title"] for s in result
    ) == sorted(
        s["title"] for s in original
    )

    assert all(
        s.get("sources") == ["PDF"]
        for s in result[1:]
    )


def test_cycle_is_rejected():
    with pytest.raises(ValueError, match="Cyclic"):
        sequence_slides(
            make_slides(),
            {
                "Overfitting": ["Model Training"],
                "Model Training": ["Overfitting"],
            },
        )


def test_unknown_prerequisite_is_rejected():
    with pytest.raises(ValueError, match="Unknown prerequisite"):
        sequence_slides(
            make_slides(),
            {"Overfitting": ["Unknown Topic"]},
        )


def test_preserves_original_order_without_dependencies():
    slides = make_slides()
    result = sequence_slides(slides, {})

    assert [s["title"] for s in result] == [
        s["title"] for s in slides
    ]
