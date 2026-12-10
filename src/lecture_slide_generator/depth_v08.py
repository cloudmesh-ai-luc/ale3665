"""Conservative, deterministic teaching-point enrichment from the uploaded PDF.

Adds only literal sentences from the cited source page, when clearly related.
It does not add facts via another model call or claim semantic entailment.
"""
from __future__ import annotations

import re
from dataclasses import replace

from .planner_v07 import TeachingUnit
from .quality_selector_v08 import terms, jaccard, is_presentation_instruction


def clean(value: str) -> str:
    return ' '.join(value.split())


def enrich_selected_units(units: list[TeachingUnit], documents: list[dict],
                          max_points: int = 4) -> list[TeachingUnit]:
    pages = {(doc['source_id'], page['page']): page['text']
             for doc in documents for page in doc['pages']}
    enriched = []
    for unit in units:
        points = list(unit.points)
        if len(points) >= max_points:
            enriched.append(unit)
            continue
        text = pages.get((unit.source_id, unit.source_page), '')
        evidence = clean(unit.evidence)
        if not text or not evidence:
            enriched.append(unit)
            continue
        cleaned_page = clean(text)
        center = cleaned_page.casefold().find(evidence.casefold())
        if center < 0:
            enriched.append(unit)
            continue
        context = cleaned_page[max(0, center-260):min(len(cleaned_page), center+len(evidence)+400)]
        sentences = [clean(s) for s in re.split(r'(?<=[.!?])\s+', context) if clean(s)]
        # The existing educational claim and its objective define relatedness.
        anchor = terms(unit.title+' '+unit.objective+' '+' '.join(unit.points))
        # Require an explicit anchor from the *topic title* as well as broad
        # contextual overlap. This prevents unrelated nearby sections, e.g.
        # underfitting, from being added to a data-leakage slide.
        title_terms = terms(unit.title)
        ranked = []
        for i, sentence in enumerate(sentences):
            if not 35 <= len(sentence) <= 260:
                continue
            if sentence[0].islower() or sentence[-1] not in '.!?':
                continue
            test_unit = replace(unit, points=(sentence,))
            if is_presentation_instruction(test_unit):
                continue
            sentence_terms = terms(sentence)
            if title_terms and not (title_terms & sentence_terms):
                continue
            score = jaccard(anchor, sentence_terms)
            if len(anchor & sentence_terms) < 2 or score < .16:
                continue
            if any(jaccard(terms(existing), sentence_terms) >= .70 for existing in points):
                continue
            ranked.append((score, -i, sentence))
        for _, _, sentence in sorted(ranked, reverse=True):
            if len(points) >= max_points:
                break
            if not any(jaccard(terms(existing), terms(sentence)) >= .70 for existing in points):
                points.append(sentence)
        enriched.append(replace(unit, points=tuple(points)))
    return enriched
