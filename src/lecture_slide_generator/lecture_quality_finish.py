"""Conservative, source-preserving final pass for v0.8 lecture outlines.

Runs *after* source validation and the existing v0.8 sequencing. No model calls,
no invented statements, and no modifications to citation objects or raw sources.
"""
from __future__ import annotations

from copy import deepcopy
import re

from .educational_sequencer import sequence_slides


def _has(pattern: str, title: str) -> bool:
    return re.search(pattern, title, re.IGNORECASE) is not None


def _is_service_model_definition(title: str) -> bool:
    """Explicitly named IaaS/PaaS/SaaS teaching slides, not comparisons/examples."""
    if _has(r"\b(compar(?:e|ison)|versus|vs\.?|examples?|case stud(?:y|ies))\b", title):
        return False
    return _has(
        r"\b(?:iaas|paas|saas)\b|\b(?:platform|software|infrastructure)\s+as\s+a\s+service\b",
        title,
    )


def _is_service_model_comparison(title: str) -> bool:
    return (_has(r"\b(compar(?:e|ison)|versus|vs\.?)\b", title)
            and _has(r"\b(?:iaas|paas|saas|service models?)\b", title))


def _is_infrastructure_detail(title: str) -> bool:
    return _has(
        r"\b(?:core compute|compute services?|storage services?|virtual networking|"
        r"vpcs?|networking fundamentals|load balancers?|serverless functions?)\b",
        title,
    ) and not _is_service_model_comparison(title)


def _is_historical_foundation(title: str) -> bool:
    return _has(r"\b(?:evolution|history|origins|timeline|capital expenditure|"
                r"operational expenditure|capex|opex)\b", title)


def _content_terms(text: str) -> set[str]:
    stop = set("a an and as at by for from has in into is it of on or the this that to was were with each one previous".split())
    return set(re.findall(r"[a-z0-9]+", text.casefold())) - stop


def _redundant_history_summary(point: str, detailed_point: str) -> bool:
    """Drop a vague chronological restatement only if a richer original is present.

    This does not try to determine semantic equivalence generally. It recognizes
    a narrow 'X evolved from A to B' summary plus a source-backed enumeration of
    the intermediate stages. Both claims must already be in the selected slide.
    """
    if not re.search(r"\bevolv(?:e|ed|es|ing)\b.*\bfrom\b.*\bto\b", point, re.I):
        return False
    if len(point) > 185 or detailed_point.count(",") < 2:
        return False
    common = _content_terms(point) & _content_terms(detailed_point)
    if len(common) < 3:
        return False
    return len(_content_terms(detailed_point) - _content_terms(point)) >= 4


def _polish_points(title: str, points: list[str]) -> list[str]:
    if not _has(r"\b(?:evolution|history|timeline|origins)\b", title):
        return points
    return [point for i, point in enumerate(points)
            if not any(i != j and _redundant_history_summary(point, other)
                       for j, other in enumerate(points))] or points


def finalize_lecture_slides(slides: list[dict]) -> list[dict]:
    """Enforce only clear prerequisite relationships, preserving everything else.

    Existing LLM ordering remains in force for unrelated topics. The first title
    slide stays fixed. Identified service-model explanations precede a comparison;
    that comparison precedes detailed infrastructure service examples. Factual
    points are never rewritten. Sequencing renumbers the slides consistently.
    """
    if len(slides) <= 1:
        return deepcopy(slides)
    copies = deepcopy(slides)
    content = copies[1:]
    names = [s["title"] for s in content]
    if len(names) != len(set(names)):
        raise ValueError("Cannot sequence a lecture with duplicate slide titles.")
    models = [s["title"] for s in content if _is_service_model_definition(s["title"])]
    comparisons = [s["title"] for s in content if _is_service_model_comparison(s["title"])]
    infrastructure = [s["title"] for s in content if _is_infrastructure_detail(s["title"])]
    foundations = [s["title"] for s in content if _is_historical_foundation(s["title"])]
    deps: dict[str, set[str]] = {}

    def before(first: str, second: str) -> None:
        if first != second:
            deps.setdefault(second, set()).add(first)

    for foundation in foundations:
        for later in models + comparisons + infrastructure:
            before(foundation, later)
    for model in models:
        for comparison in comparisons:
            before(model, comparison)
        for detail in infrastructure:
            before(model, detail)
    for comparison in comparisons:
        for detail in infrastructure:
            before(comparison, detail)

    # All these constraints form foundation -> model -> comparison -> detail.
    # None of the classifications overlap, so a dependency cycle is impossible.
    ordered = sequence_slides(copies, {k: sorted(v) for k, v in deps.items()})
    for slide in ordered[1:]:
        points = slide.get("points", [])
        if isinstance(points, list):
            slide["points"] = _polish_points(slide["title"], points)
    return ordered
