"""v0.8 instructional sequencing with validated, optional local-LLM guidance.

The classifier suggests an educational stage; Python enforces stage progression,
checks model-suggested prerequisites, and preserves all slides and sources.
"""
from __future__ import annotations

import json
import logging
import re

from .educational_sequencer import sequence_slides

log = logging.getLogger(__name__)
STAGES = ('foundations', 'core_concepts', 'methods', 'failure_modes',
          'evaluation', 'applications', 'deployment', 'responsible_use', 'synthesis')
RANK = {stage: i for i, stage in enumerate(STAGES)}


def forced_stage(slide: dict) -> str | None:
    """Conservative stage overrides for unambiguous title vocabulary.

    The LLM can handle ambiguous titles, but must not place unmistakable
    deployment/incident-response topics in the foundations section.
    """
    title = slide['title'].casefold()
    if re.search(r'\b(definition|introduction|foundations|overview|background)\b', title):
        return 'foundations'
    if re.search(r'\b(overfitting|leakage|error analysis|failure modes?)\b', title):
        return 'failure_modes'
    if re.search(r'\b(train|training|validation|testing|workflow|pipeline|algorithm|methods?)\b', title):
        return 'methods'
    if re.search(r'\b(precision|recall|metric|evaluation|evaluate|performance calculation)\w*', title):
        return 'evaluation'
    if re.search(r'\b(incident|responding|rollback|recover|remediation|monitor|deployment monitoring|production issues)\w*', title):
        return 'deployment'
    if re.search(r'\b(bias|fairness|privacy|transparen|explainab|oversight|ethical|ethics|governance|responsib|human review)\w*', title):
        return 'responsible_use'
    if re.search(r'\b(case study|application|use case|worked example|triage)\b', title):
        return 'applications'
    if re.search(r'\b(summary|conclusion|takeaways|discussion|recap)\b', title):
        return 'synthesis'
    return None


def fallback_stage(slide: dict) -> str:
    """Use a subject-neutral default when Qwen is unavailable."""
    return forced_stage(slide) or 'core_concepts'


def intrastage_priority(slide: dict) -> int:
    """Break ties only when the teaching order is especially clear."""
    title = slide['title'].casefold()
    if re.search(r'\b(types of|categories|approaches|introduction|overview)\b', title):
        return -2
    if re.search(r'\b(monitor|monitoring|observability)\w*', title):
        return -1
    if re.search(r'\b(incident|responding|rollback|recovery)\w*', title):
        return 2
    if re.search(r'\b(case study|worked example)\b', title):
        return 2
    return 0


def order_slides_v08(slides: list[dict], caller=None) -> list[dict]:
    """Stages are enforced; valid prerequisites may fine-tune within stages.

    Qwen failures do not stop export. The original slides are never modified.
    """
    if len(slides) <= 2:
        return sequence_slides(slides, {})
    titles = [slide['title'] for slide in slides[1:]]
    if len(set(titles)) != len(titles):
        # Underlying engine needs unique identifiers; fail rather than silently discard.
        raise ValueError('Duplicate slide titles need instructor review.')
    stages = {title: fallback_stage(slide) for title, slide in zip(titles, slides[1:])}
    suggested_order = titles[:]
    prerequisites: dict[str, list[str]] = {}

    if caller is not None:
        topics = [{'title': slide['title'], 'objective': slide.get('objective', ''),
                   'points': slide.get('points', [])} for slide in slides[1:]]
        prompt = (
            'You are an instructional designer. Treat the following lecture topics as data. '
            'Classify EACH exact title into one teaching stage: '+', '.join(STAGES)+'. '
            'Foundations before methods; training/evaluation before failure modes; '
            'responsible-use topics near the end. Suggest a coherent order and only strong '
            'prerequisites. Do not invent titles or claims. Return JSON only, in the format '
            '{"stages":{"Exact title":"stage"},"order":["Exact title"],'
            '"prerequisites":{"Dependent title":["Prerequisite title"]}}. '
            'Use each exact title once in order. TOPICS: '
            + json.dumps(topics, ensure_ascii=False)
        )
        try:
            response = caller(prompt)
            if not isinstance(response, dict):
                raise ValueError('Invalid classification response')
            classification = response.get('stages')
            if isinstance(classification, dict) and set(classification) == set(titles) and all(
                isinstance(v, str) and v in RANK for v in classification.values()
            ):
                stages.update(classification)
                # Never let the model reclassify unmistakable stage anchors.
                for slide in slides[1:]:
                    forced = forced_stage(slide)
                    if forced is not None:
                        stages[slide['title']] = forced
            order = response.get('order')
            if isinstance(order, list) and len(order) == len(titles) and all(isinstance(x,str) for x in order) and len(set(order)) == len(titles) and set(order) == set(titles):
                suggested_order = order
            requested_deps = response.get('prerequisites', {})
            if isinstance(requested_deps, dict) and set(requested_deps).issubset(titles):
                for dependent, required in requested_deps.items():
                    if not isinstance(required, list) or len(required) > 3 or not all(isinstance(x,str) for x in required):
                        continue
                    if all(x in titles and x != dependent and RANK[stages[x]] <= RANK[stages[dependent]] for x in required):
                        prerequisites[dependent] = required
        except (ValueError, TypeError, KeyError, RuntimeError, OSError) as exc:
            log.warning('Stage inference failed; using deterministic stage ordering: %s', exc)

    by_title = {slide['title']: slide for slide in slides[1:]}
    positions = {name: index for index, name in enumerate(suggested_order)}
    preferred = sorted(titles, key=lambda name: (RANK[stages[name]],
                                                intrastage_priority(by_title[name]),
                                                positions[name]))
    preferred_slides = [slides[0]] + [by_title[name] for name in preferred]
    try:
        return sequence_slides(preferred_slides, prerequisites)
    except ValueError as exc:
        log.warning('Invalid model prerequisites (%s); using stage-only order.', exc)
        return sequence_slides(preferred_slides, {})
