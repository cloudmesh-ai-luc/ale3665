"""Fast offline regression tests for the one-step v0.8 release."""
from io import BytesIO

import pytest
from pptx import Presentation

from lecture_slide_generator.planner_v07 import TeachingUnit, InsufficientContentError
from lecture_slide_generator.quality_selector_v08 import select_teaching_units, is_presentation_instruction
from lecture_slide_generator.sequencing_v08 import order_slides_v08
from lecture_slide_generator.presentation_v08 import generate_presentation_v08


def make_unit(i, sid='S1', points=None):
    return TeachingUnit(title=f'Topic {i}', objective=f'Learn about {i}',
                        points=tuple(points or [f'Concept {i} is distinct educational material.']),
                        source_id=sid, source_page=1, category='definition',
                        evidence=f'Source sentence {i} explaining the concept.')


def test_source_coverage_and_count():
    chosen = select_teaching_units([make_unit(1), make_unit(2), make_unit(3, 'S2'),
                                    make_unit(4, 'S3')], ['S1','S2','S3'], 4)
    assert len(chosen) == 3
    assert {u.source_id for u in chosen} == {'S1','S2','S3'}


def test_filters_instructions_not_teaching():
    bad = make_unit(2, points=['Include evaluation metrics in the presentation.'])
    assert is_presentation_instruction(bad)
    assert [x.title for x in select_teaching_units([make_unit(1),bad], ['S1'], 2)] == ['Topic 1']


def test_refuses_padded_decks():
    with pytest.raises(InsufficientContentError):
        select_teaching_units([make_unit(1)], ['S1'], 5)


def make_slides():
    titles = ['Lecture', 'Overfitting', 'Bias in AI Systems', 'Training and Evaluation',
              'Definition of AI', 'Supervised Learning']
    return [{'title': title, 'number': i+1, 'points':['A sourced fact.'],
             'sources': [] if i==0 else [{'document':'S1','page':1,'evidence':'A sourced fact.'}]}
            for i,title in enumerate(titles)]


def test_fallback_sequencing_teaches_methods_before_failure_modes():
    result = order_slides_v08(make_slides(), caller=None)
    titles = [slide['title'] for slide in result]
    assert titles.index('Definition of AI') < titles.index('Training and Evaluation')
    assert titles.index('Training and Evaluation') < titles.index('Overfitting')
    assert titles.index('Overfitting') < titles.index('Bias in AI Systems')
    assert sorted(slide['number'] for slide in result) == list(range(1,7))


def test_bad_qwen_output_does_not_break_sequencing():
    result = order_slides_v08(make_slides(), caller=lambda _prompt: {'order':['invented']})
    assert len(result) == 6


def test_render_preserves_text_and_count():
    content = {'slides': [
        {'title':'Lecture', 'bullets':[]},
        {'title':'Single point', 'bullets':['One approved sentence.']},
        {'title':'Workflow', 'bullets':['Step one.', 'Step two.','Step three.']},
        {'title':'Comparison', 'bullets':['Option A.','Option B.','Option C.','Option D.']},
    ]}
    stream = generate_presentation_v08('Lecture','advanced',4, content)
    prs = Presentation(stream)
    assert len(prs.slides) == 4
    text = ' '.join(shape.text for slide in prs.slides for shape in slide.shapes if shape.has_text_frame)
    for line in ['One approved sentence.', 'Step one.', 'Step two.', 'Option D.']:
        assert line in text


def test_depth_never_invents_content():
    from lecture_slide_generator.depth_v08 import enrich_selected_units
    unit = TeachingUnit(title='Supervised Learning', objective='Explain labeled training examples',
                        points=('Supervised learning uses labeled examples.',), source_id='S1',
                        source_page=1, category='definition',
                        evidence='Supervised learning uses labeled examples.')
    page = ('Supervised learning uses labeled examples. '
            'Labeled examples allow models to learn patterns for supervised learning classification. '
            'Unrelated topics are ignored.')
    updated = enrich_selected_units([unit], [{'source_id':'S1', 'pages':[{'page':1,'text':page}]}])
    assert updated[0].points[0] == unit.points[0]
    for added in updated[0].points[1:]:
        assert added in page
