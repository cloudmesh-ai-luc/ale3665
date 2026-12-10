"""Offline tests; Qwen is mocked, so no model download is required."""
from lecture_slide_generator.teaching_unit_extractor import (
    normalized, split_page, units_from_chunk,
)

CHUNK = {"filename": "Lecture.pdf", "page": 2,
         "text": "Supervised learning trains a model using labeled examples. "
                 "A held-out test set evaluates generalization."}


def test_normalize_whitespace():
    assert normalized(" Supervised  learning\ntrains ") == "supervised learning trains"


def test_small_page_single_chunk():
    assert split_page("a short page") == ["a short page"]


def test_evidence_passes_when_verbatim():
    def fake(prompt):
        return {"units": [{
            "title": "Supervised Learning", "objective": "Explain supervised learning",
            "category": "definition", "points": ["Models learn from labeled examples."],
            "evidence": "Supervised learning trains a model using labeled examples.",
        }]}
    units, rejected = units_from_chunk(CHUNK, fake)
    assert len(units) == 1 and rejected == 0
    assert units[0].source_page == 2


def test_fabricated_evidence_rejected():
    def fake(prompt):
        return {"units": [{
            "title": "Unsupported", "objective": "Explain a claim",
            "category": "example", "points": ["An unsupported claim"],
            "evidence": "The lecture proves this with a specific example.",
        }]}
    units, rejected = units_from_chunk(CHUNK, fake)
    assert units == [] and rejected == 1


def test_invalid_schema_rejected():
    units, rejected = units_from_chunk(CHUNK, lambda prompt: {"units": [{"title": "Oops"}]})
    assert units == [] and rejected == 1
