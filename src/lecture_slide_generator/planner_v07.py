
"""Source-backed, slide-count-preserving lecture planner v0.7.

Standalone experimental module. Does not modify the current
FastAPI application or existing lecture workflow.
"""

import re
from dataclasses import dataclass


TEACHING_ORDER = {
    "foundation": 0,
    "definition": 1,
    "comparison": 2,
    "mechanism": 3,
    "example": 4,
    "application": 5,
    "evaluation": 6,
    "ethics": 7,
    "summary": 8,
}


@dataclass(frozen=True)
class TeachingUnit:
    title: str
    objective: str
    points: tuple[str, ...]
    source_id: str
    source_page: int
    category: str
    evidence: str


class InsufficientContentError(ValueError):
    """The source material cannot support the requested slide count."""


def normalize(text: str) -> str:
    """Normalize text for basic exact-content deduplication."""
    return " ".join(re.findall(r"\w+", text.casefold()))


def validate_unit(unit: TeachingUnit) -> None:
    """Reject units without essential teaching or source information."""

    if not all([
        unit.title.strip(),
        unit.objective.strip(),
        unit.source_id.strip(),
        unit.evidence.strip(),
    ]):
        raise ValueError("Teaching units require source-backed content.")

    if unit.source_page < 1:
        raise ValueError("Source page must be positive.")

    if unit.category not in TEACHING_ORDER:
        raise ValueError(f"Unknown teaching category: {unit.category}")

    if not unit.points or any(not point.strip() for point in unit.points):
        raise ValueError("Teaching units need nonempty teaching points.")


def deduplicate_units(
    units: list[TeachingUnit],
) -> list[TeachingUnit]:
    """Remove repeated teaching units without inventing replacements."""

    unique = []
    seen = set()

    for unit in units:
        validate_unit(unit)

        # Identical teaching points should not create separate slides,
        # even when the model generated different titles.
        signature = tuple(sorted(
            normalize(point) for point in unit.points
        ))

        if signature not in seen:
            seen.add(signature)
            unique.append(unit)

    return unique


def plan_slides(
    units: list[TeachingUnit],
    title: str,
    requested_slides: int,
) -> dict:
    """Return exactly the requested count or report insufficient material."""

    if not title.strip():
        raise ValueError("Presentation title is required.")

    if not 2 <= requested_slides <= 60:
        raise ValueError("Slide count must be between 2 and 60.")

    unique = deduplicate_units(units)
    required_content = requested_slides - 1

    if len(unique) < required_content:
        raise InsufficientContentError(
            f"Requested {requested_slides} slides, but only "
            f"{len(unique)} distinct source-backed teaching units "
            "are available. Extract more evidence-backed subtopics, "
            "provide additional material, or ask the professor "
            "to approve a different slide count."
        )

    # Order by pedagogical category. Preserve original order
    # for concepts within the same category.
    ordered = sorted(
        unique,
        key=lambda unit: TEACHING_ORDER[unit.category],
    )

    chosen = ordered[:required_content]

    slides = [{
        "number": 1,
        "title": title.strip(),
        "type": "title",
        "points": [],
        "sources": [],
    }]

    for index, unit in enumerate(chosen, start=2):
        slides.append({
            "number": index,
            "title": unit.title,
            "type": unit.category,
            "objective": unit.objective,
            "points": list(unit.points),
            "sources": [{
                "document": unit.source_id,
                "page": unit.source_page,
                "evidence": unit.evidence,
            }],
        })

    assert len(slides) == requested_slides

    return {
        "title": title.strip(),
        "requested_slides": requested_slides,
        "actual_slides": len(slides),
        "available_unique_units": len(unique),
        "slides": slides,
    }
