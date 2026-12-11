"""v0.8 conservative concept filtering and balanced selection.

Never creates new educational claims. Selection and ordering are separate.
"""
from __future__ import annotations

import re
from collections import Counter
from difflib import SequenceMatcher

from .planner_v07 import TeachingUnit, InsufficientContentError, deduplicate_units, normalize
from .sequencing_v08 import fallback_stage

STOP = frozenset('the a an and or in on of for to with by from as is are how what why it its this that ai systems system model models learning concept concepts understanding explain describe'.split())


def terms(value: str) -> set[str]:
    return {w for w in re.findall(r'[a-z0-9]+', value.lower()) if w not in STOP and (len(w)>2 or w.isdigit())}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def is_presentation_instruction(unit: TeachingUnit) -> bool:
    """Reject overt instructions to the deck author, not lecture subject matter."""
    title = unit.title.lower()
    body = ' '.join(unit.points).strip().lower()
    author_terms = ('slide', 'presentation', 'slide deck', 'instructor')
    if not any(x in (title+' '+body) for x in author_terms):
        return False
    patterns = (r'^(include|add|insert|create|provide|show|put)\b',
                r'^instructors? (should|must|need)\b',
                r'^(slides?|presentations?) (should|must|need)\b')
    return any(re.search(pattern, text) for text in (body, title) for pattern in patterns) or (
        'in presentations' in title or 'in ai presentations' in title
    )


def too_similar(a: TeachingUnit, b: TeachingUnit) -> bool:
    if normalize(a.title) == normalize(b.title):
        return True
    a_title, b_title = terms(a.title), terms(b.title)
    a_body, b_body = terms(' '.join(a.points)), terms(' '.join(b.points))
    if a_body and b_body and jaccard(a_body, b_body) >= .82:
        return True
    if len(a_title & b_title) >= 2 and jaccard(a_title, b_title) >= .82 and jaccard(a_body, b_body) >= .45:
        return True
    # Identical ideas with slightly altered wording and overlapping evidence.
    if SequenceMatcher(None, normalize(a.title), normalize(b.title)).ratio() >= .90 and jaccard(a_body, b_body) >= .65:
        return True
    # Avoid spending two short lecture slides on nearly identical deployment
    # monitoring concepts. Apply only when both are explicitly about monitoring
    # and mention the same performance dimension; do not merge arbitrary
    # monitoring topics with different substantive content.
    a_name, b_name = normalize(a.title), normalize(b.title)
    if ('monitor' in a_name and 'monitor' in b_name
            and 'performance' in (a_name + ' ' + ' '.join(a.points)).lower()
            and 'performance' in (b_name + ' ' + ' '.join(b.points)).lower()
            and min(len(a.points), len(b.points)) <= 2):
        return True
    return False


def quality_score(unit: TeachingUnit) -> float:
    text = ' '.join(unit.points)
    # Prefer details but don't reward verbose filler without bounds.
    return (1.8 * min(len(unit.points), 4)
            + min(len(terms(text)), 65) / 18
            + min(len(terms(unit.objective)), 12) / 20)


def select_teaching_units(units: list[TeachingUnit], source_ids: list[str],
                          requested_slides: int) -> list[TeachingUnit]:
    """Return exactly N-1 supported concepts, or report the shortage.

    Selection reserves source coverage before balancing quality and diversity.
    No LLM inference and no new claims.
    """
    if not 2 <= requested_slides <= 60:
        raise ValueError('Slide count must be between 2 and 60.')
    if not source_ids or len(set(source_ids)) != len(source_ids):
        raise ValueError('Source IDs must be present and unique.')
    count = requested_slides - 1
    if count < len(source_ids):
        raise ValueError('Not enough content slides to cover every PDF.')
    unique = deduplicate_units(units)
    candidates = [unit for unit in unique if not is_presentation_instruction(unit)]
    missing = set(source_ids) - {unit.source_id for unit in candidates}
    if missing:
        raise ValueError('The selected teaching units do not cover every PDF. Missing source IDs: '+', '.join(sorted(missing)))

    selected: list[TeachingUnit] = []
    remaining = list(candidates)
    counts = Counter()
    section_counts = Counter()

    def eligible(unit: TeachingUnit) -> bool:
        return not any(too_similar(unit, old) for old in selected)

    def choose(pool: list[TeachingUnit]) -> TeachingUnit:
        def score(unit: TeachingUnit):
            relative = max((jaccard(terms(unit.title+' '+unit.objective),
                                    terms(other.title+' '+other.objective))
                            for other in selected), default=0)
            stage = fallback_stage({'title': unit.title})
            chosen_stages = {fallback_stage({'title': other.title}) for other in selected}
            # Prefer broad foundations, then reserve variety across stages.
            # Never fabricate a missing concept to satisfy these preferences.
            stage_bonus = 2.4 if stage == 'foundations' else 1.2 if stage == 'core_concepts' else 0
            stage_diversity = 1.6 if stage not in chosen_stages else 0
            # Distribute slides across distinct source pages / Markdown
            # sections instead of filling a deck from one local cluster.
            section_uses = section_counts[(unit.source_id, unit.source_page)]
            section_diversity = 2.2 if section_uses == 0 else -3.0 * section_uses
            return (quality_score(unit) + stage_bonus + stage_diversity
                    + section_diversity - 2.5 * relative - .8 * counts[unit.source_id])
        return max(pool, key=score)

    def accept(unit: TeachingUnit):
        remaining.remove(unit)
        selected.append(unit)
        counts[unit.source_id] += 1
        section_counts[(unit.source_id, unit.source_page)] += 1

    for source in source_ids:
        options = [unit for unit in remaining if unit.source_id == source and eligible(unit)]
        if not options:
            raise ValueError('Cannot cover every PDF with sufficiently distinct concepts: '+source)
        accept(choose(options))

    while len(selected) < count:
        options = [unit for unit in remaining if eligible(unit)]
        if not options:
            raise InsufficientContentError(
                f'Requested {requested_slides} slides, but only {len(selected)} distinct '
                'teaching units remain after quality checks. Choose a smaller deck, '
                'provide more material, or review rejected concepts.')
        accept(choose(options))
    return selected
