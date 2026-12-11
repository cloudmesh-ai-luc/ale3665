"""Final display-only cleanup for near-duplicate source-backed teaching points.

Inputs have already passed source evidence checks. This function only selects
among existing full points; it never generates or paraphrases educational facts.
"""
from __future__ import annotations
import re

STOP = frozenset('a an and are as at be by for from has have in into is it its of on or that the their these this to via was were with you your'.split())


def terms(value: str) -> set[str]:
    return {w for w in re.findall(r'[a-z0-9]+', value.lower()) if w not in STOP}


def heading_fragment(value: str) -> bool:
    """Recognize a source heading prefixed to a redundant explanatory bullet."""
    s = value.strip()
    return bool(re.search(r'\b(?:examples? of|details|overview|fundamentals|what it is)\b', s[:90], re.I)) and (
        bool(re.search(r'\b(?:examples? of|details|overview|fundamentals)\b', s[:50], re.I))
        or ' - ' in s[:70] or ' * ' in s[:90] or ' — ' in s[:70]
    )


def refine_points_v3(points: list[str]) -> list[str]:
    """Remove redundant restatements and avoid replacing them with hallucinations.

    Require 7 overlapping meaningful tokens and >= 68% coverage of the
    shorter point. Distinct comparisons and short concepts are preserved.
    A later, meaningfully richer non-heading point may replace a shorter
    restatement; otherwise the earlier point wins.
    """
    kept: list[str] = []
    for point in points:
        candidate = point.strip()
        if not candidate:
            continue
        current_terms = terms(candidate)
        match = None
        for index, previous in enumerate(kept):
            old_terms = terms(previous)
            if not current_terms or not old_terms:
                continue
            intersection = len(current_terms & old_terms)
            if intersection >= 7 and intersection / min(len(current_terms), len(old_terms)) >= .68:
                match = index
                break
        if match is None:
            kept.append(candidate)
            continue
        previous = kept[match]
        new_information = len(current_terms - terms(previous))
        # If the additional point is source-heading leakage or very verbose,
        # prefer the simpler, self-contained existing teaching point.
        if (not heading_fragment(candidate)
                and new_information >= 3
                and len(candidate) <= 190
                and len(candidate) <= 1.7 * len(previous)):
            kept[match] = candidate
    return kept
