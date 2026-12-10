"""Offline tests for tightened sequencing, relevance and depth rules."""
from dataclasses import replace

from lecture_slide_generator.planner_v07 import TeachingUnit
from lecture_slide_generator.quality_selector_v08 import too_similar, select_teaching_units
from lecture_slide_generator.sequencing_v08 import fallback_stage, order_slides_v08
from lecture_slide_generator.depth_v08 import enrich_selected_units


def unit(title, source_id='S1', points=('A specific source-grounded statement.',), page=1):
    return TeachingUnit(title=title, objective=f'Explain {title}', points=points,
                        source_id=source_id, source_page=page, category='definition',
                        evidence=points[0])


def test_monitoring_overlap_is_detected():
    a = unit('Monitoring After Deployment', points=('Monitor data distribution, performance, and human feedback.',))
    b = unit('Monitoring AI Performance', points=('Performance measured on a test set may change during monitoring.',))
    assert too_similar(a, b)
    assert not too_similar(a, unit('Monitoring Disk Capacity', points=('Disk bytes may be exhausted.',)))


def test_essential_fundamentals_preferred():
    units = [unit('Specific Experimental Detail', points=('One detailed explanation of a specialized experimental scenario.',)),
             unit('Definition of Artificial Intelligence', points=('AI performs tasks that involve perception, reasoning, prediction, or language.',)),
             unit('Monitoring After Deployment', points=('Monitor performance.',)),
             unit('Evaluation Metrics', points=('Evaluate models.',))]
    chosen = select_teaching_units(units, ['S1'], 3)
    assert 'Definition of Artificial Intelligence' in [u.title for u in chosen]


def test_clear_deployment_and_failure_topics_stay_in_stage():
    assert fallback_stage({'title':'Responding to AI System Issues'}) == 'deployment'
    assert fallback_stage({'title':'Monitoring AI Performance'}) == 'deployment'
    assert fallback_stage({'title':'Data Leakage'}) == 'failure_modes'
    assert fallback_stage({'title':'Overfitting'}) == 'failure_modes'
    assert fallback_stage({'title':'Training, Validation, and Testing'}) == 'methods'


def test_qwen_misclassification_cannot_move_incident_response_to_start():
    names = ['Lecture', 'Responding to AI System Issues', 'Precision and Recall',
             'Data Leakage', 'Training, Validation, and Testing',
             'Definition of AI', 'Monitoring After Deployment', 'Bias in AI Systems']
    slides = [{'title':name, 'number':i+1, 'points':['Some content.'], 'sources':[]}
              for i,name in enumerate(names)]
    titles = names[1:]
    response = {'stages': {title:'core_concepts' for title in titles},
                'order':titles, 'prerequisites':{}}
    result = order_slides_v08(slides, caller=lambda prompt: response)
    order = [x['title'] for x in result]
    assert order.index('Definition of AI') < order.index('Training, Validation, and Testing')
    assert order.index('Training, Validation, and Testing') < order.index('Data Leakage')
    assert order.index('Data Leakage') < order.index('Precision and Recall')
    assert order.index('Monitoring After Deployment') < order.index('Responding to AI System Issues')
    assert order.index('Responding to AI System Issues') < order.index('Bias in AI Systems')
    assert len(order) == len(names)


def test_enrichment_does_not_mix_underfitting_into_data_leakage():
    evidence = 'Data leakage occurs when future information influences model training or testing.'
    underfitting = 'Underfitting happens when models are too simple to capture important patterns.'
    page = evidence + ' ' + underfitting
    original = unit('Data Leakage', points=(evidence,))
    updated = enrich_selected_units([original], [{'source_id':'S1','pages':[{'page':1,'text':page}]}])
    assert underfitting not in updated[0].points
    assert updated[0].points[0] == evidence


def test_enrichment_can_add_relevant_source_sentence():
    evidence = 'Data leakage occurs when information unavailable at prediction time influences evaluation.'
    extra = 'Data leakage can make model evaluation look more accurate than it would be on unseen data.'
    original = unit('Data Leakage', points=(evidence,))
    updated = enrich_selected_units([original], [{'source_id':'S1','pages':[{'page':1,'text':evidence+' '+extra}]}])
    assert all(p in evidence+' '+extra for p in updated[0].points)
    assert len(updated[0].points) <= 4
