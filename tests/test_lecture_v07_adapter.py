
"""Tests for the Version 0.7 lecture workspace adapter.

Tests cover:
- Compatibility with the existing FastAPI Plan schema
- Source IDs and page attribution
- Preservation of the requested slide count
- Rejection of insufficient educational content
- Rejection of uncovered PDF sources
- Integration with the educational sequencing function

All tests run offline. Qwen calls are mocked.
"""

import pytest

from lecture_slide_generator import lecture_v07_adapter as adapter
from lecture_slide_generator.planner_v07 import (
    InsufficientContentError,
    TeachingUnit,
)
from lecture_slide_generator.lecture_routes import Plan


def make_documents():
    """Create two synthetic PDF documents."""

    return [
        {
            "source_id": "S1",
            "filename": "foundations.pdf",
            "pages": [
                {
                    "page": 1,
                    "text": "Artificial intelligence concepts.",
                }
            ],
        },
        {
            "source_id": "S2",
            "filename": "methods.pdf",
            "pages": [
                {
                    "page": 2,
                    "text": "Model training and evaluation.",
                }
            ],
        },
    ]


def fake_extractor(chunk):
    """Simulate teaching-unit extraction without calling Qwen."""

    if chunk["filename"] == "S1":
        unit = TeachingUnit(
            title="AI Foundations",
            objective="Introduce artificial intelligence.",
            points=(
                "Understand artificial intelligence fundamentals.",
            ),
            source_id="S1",
            source_page=1,
            category="definition",
            evidence="Artificial intelligence concepts.",
        )

    else:
        unit = TeachingUnit(
            title="Model Evaluation",
            objective="Explain model evaluation.",
            points=(
                "Evaluate machine learning models.",
            ),
            source_id="S2",
            source_page=2,
            category="evaluation",
            evidence="Model training and evaluation.",
        )

    return [unit], 0


@pytest.fixture
def mock_qwen(monkeypatch):
    """Prevent calls to the real LLM during adapter testing."""

    monkeypatch.setattr(
        adapter,
        "units_from_chunk",
        fake_extractor,
    )

    monkeypatch.setattr(
        adapter,
        "order_lecture_slides",
        lambda slides: slides,
    )


def test_adapter_preserves_api_schema(mock_qwen):
    """Ensure the adapter returns the expected FastAPI structure."""

    result = adapter.create_outline_v07(
        make_documents(),
        "Introduction to AI",
        "beginner",
        3,
    )

    validated = Plan.model_validate(result)

    assert validated.title == "Introduction to AI"
    assert validated.skill_level == "beginner"

    assert len(validated.outline) == 2
    assert len(validated.sources) == 2

    assert {
        sid
        for slide in validated.outline
        for sid in slide.source_ids
    } == {"S1", "S2"}

    assert validated.outline[1].source_pages == {
        "S2": [2]
    }


def test_adapter_rejects_insufficient_content(mock_qwen):
    """Do not fabricate or repeat concepts to fill the slide count."""

    with pytest.raises(InsufficientContentError):
        adapter.create_outline_v07(
            make_documents(),
            "Introduction to AI",
            "beginner",
            5,
        )



def test_adapter_rejects_uncovered_source(monkeypatch):
    """Reject a plan that has enough units but omits an uploaded PDF."""

    def one_source_only(chunk):
        if chunk["filename"] == "S2":
            return [], 0

        # Return two distinct units from S1 so the planner
        # has enough content to create three total slides.
        first, _ = fake_extractor(chunk)

        second = TeachingUnit(
            title="AI System Types",
            objective="Compare approaches to artificial intelligence.",
            points=(
                "Rule-based systems use explicitly defined rules.",
                "Learning-based systems identify patterns in data.",
            ),
            source_id="S1",
            source_page=1,
            category="comparison",
            evidence="Artificial intelligence concepts.",
        )

        return first + [second], 0

    monkeypatch.setattr(
        adapter,
        "units_from_chunk",
        one_source_only,
    )

    monkeypatch.setattr(
        adapter,
        "order_lecture_slides",
        lambda slides: slides,
    )

    with pytest.raises(
        ValueError,
        match="do not cover every PDF",
    ):
        adapter.create_outline_v07(
            make_documents(),
            "Introduction to AI",
            "beginner",
            3,
        )


def test_adapter_preserves_requested_slide_count(mock_qwen):
    """Confirm the title and two content slides are preserved."""

    result = adapter.create_outline_v07(
        make_documents(),
        "Introduction to AI",
        "intermediate",
        3,
    )

    assert len(result["outline"]) + 1 == 3


def test_adapter_uses_educational_sequencing(monkeypatch):
    """Verify that the adapter applies the sequencing function."""

    monkeypatch.setattr(
        adapter,
        "units_from_chunk",
        fake_extractor,
    )

    calls = []

    def fake_sequencer(slides):
        calls.append(len(slides))

        # Return a reversed content order while keeping
        # the presentation title slide first.
        result = [slides[0]] + list(reversed(slides[1:]))

        for number, slide in enumerate(result, start=1):
            slide["number"] = number

        return result

    monkeypatch.setattr(
        adapter,
        "order_lecture_slides",
        fake_sequencer,
    )

    result = adapter.create_outline_v07(
        make_documents(),
        "Introduction to AI",
        "intermediate",
        3,
    )

    assert calls == [3]

    titles = [slide["title"] for slide in result["outline"]]

    assert titles == [
        "Model Evaluation",
        "AI Foundations",
    ]

    assert len(result["outline"]) == 2
