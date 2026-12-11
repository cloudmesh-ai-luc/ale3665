"""Regression tests for optional instructor title and source-aware presentation polish."""
from pathlib import Path
import re

from lecture_slide_generator.slide_quality import display_text
from lecture_slide_generator.sequencing_v08 import intrastage_priority


def test_document_title_is_empty_required_placeholder():
    html = (Path(__file__).resolve().parents[1]
            / 'src/lecture_slide_generator/lecture_workspace.html').read_text(encoding='utf-8')
    tags = [match.group(0) for match in re.finditer(r'<input\b[^>]*>', html, flags=re.I)
            if re.search(r'\bid\s*=\s*(["\'])title\1', match.group(0), flags=re.I)]
    assert len(tags) == 1
    tag = tags[0]
    assert 'placeholder="Enter a presentation title (e.g., Introduction to Cloud Computing)"' in tag
    assert not re.search(r'\bvalue\s*=', tag, flags=re.I)
    assert re.search(r'\brequired\b', tag, flags=re.I)


def test_inline_phase_heading_is_cleaned_without_rewriting_claim():
    raw = ('Phase Breakdown ### Phase 1: Capital Expenditure (CapEx) Era (1990–2010) '
           '— What it is: The traditional data center model.')
    assert display_text(raw) == ('Capital Expenditure (CapEx) Era (1990–2010): '
                                 'The traditional data center model.')


def test_service_definition_precedes_comparison():
    model = {'title': 'Platform as a Service (PaaS)'}
    comparison = {'title': 'Comparison of SaaS with IaaS and PaaS'}
    assert intrastage_priority(model) < intrastage_priority(comparison)


def test_unrelated_heading_or_comparison_untouched():
    assert display_text('2. What is cloud computing?') == 'What is cloud computing?'
    assert intrastage_priority({'title': 'Evolution of Computing'}) == -3
