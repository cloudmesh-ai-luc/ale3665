"""Regression tests from the user's Dec 10 Cloud Computing demo plus safe controls."""
from copy import deepcopy

from lecture_slide_generator.lecture_quality_finish import finalize_lecture_slides


def make_slides(titles):
    return ([{"title": "Introduction to Cloud Computing", "points": [], "sources": [], "number": 1}]
            + [{"title": title, "points": [f"Fact about {title}"],
                "sources": [{"document": "S1", "page": i, "evidence": f"Source {i}"}], "number": i + 1}
               for i, title in enumerate(titles, 1)])


def test_real_deck_prerequisites_are_enforced_without_hallucinating():
    names = ["Evolution of Computing", "Characteristics of the Capital Expenditure Era",
             "Core Compute Services", "Comparison of SaaS with IaaS and PaaS",
             "Platform as a Service (PaaS)", "IAM Policy Example", "Cost Optimization Case Study"]
    slides = make_slides(names)
    before = deepcopy(slides)
    result = finalize_lecture_slides(slides)
    ordered = [s["title"] for s in result[1:]]
    assert ordered.index("Evolution of Computing") < ordered.index("Platform as a Service (PaaS)")
    assert ordered.index("Characteristics of the Capital Expenditure Era") < ordered.index("Core Compute Services")
    assert ordered.index("Platform as a Service (PaaS)") < ordered.index("Comparison of SaaS with IaaS and PaaS")
    assert ordered.index("Comparison of SaaS with IaaS and PaaS") < ordered.index("Core Compute Services")
    assert ordered.index("IAM Policy Example") < ordered.index("Cost Optimization Case Study")
    assert len(result) == len(slides)
    assert sorted(s["sources"][0]["page"] for s in result[1:]) == list(range(1, len(slides)))
    assert [s["number"] for s in result] == list(range(1, len(slides)+1))
    assert slides == before  # inputs never mutated


def test_unrelated_topics_are_not_reordered_or_rewritten():
    names = ["Vaccination Risks", "Data Governance", "Research Methods"]
    slides = make_slides(names)
    assert [s["title"] for s in finalize_lecture_slides(slides)] == [s["title"] for s in slides]
    assert all(x["points"] == y["points"] for x,y in zip(finalize_lecture_slides(slides), slides))


def test_redundant_evolution_overview_drops_but_details_remain():
    slides = make_slides(["Evolution of Computing"])
    summary = "Computing evolved from Mainframe Era to Cloud Computing, with each era building on the previous one."
    detail = "Cloud Computing is the culmination of Mainframe Era, Client-Server Architecture, Metacomputing/Grid Computing, and Virtualization."
    slides[1]["points"] = [summary, detail]
    result = finalize_lecture_slides(slides)
    assert result[1]["points"] == [detail]
    assert result[1]["sources"] == slides[1]["sources"]


def test_distinct_history_content_remains():
    slides = make_slides(["Evolution of Computing"])
    sentences = ["The IBM System/360 entered service in 1964.",
                 "Cloud Computing emerged with metered on-demand services in the 2000s."]
    slides[1]["points"] = sentences
    assert finalize_lecture_slides(slides)[1]["points"] == sentences


def test_comparison_without_named_models_before_compute_detail():
    slides = make_slides(["Core Compute Services", "Comparison of SaaS with IaaS and PaaS"])
    result = finalize_lecture_slides(slides)
    assert result[1]["title"] == "Comparison of SaaS with IaaS and PaaS"
    assert result[2]["title"] == "Core Compute Services"


def test_other_definitions_not_forced_into_cloud_model_order():
    slides = make_slides(["Core Compute Services", "Definition of Malware"])
    result = finalize_lecture_slides(slides)
    assert [s["title"] for s in result] == [s["title"] for s in slides]


def test_title_slide_caption_does_not_claim_instructor_approval():
    from pathlib import Path
    p = (Path(__file__).resolve().parents[1] /
         "src/lecture_slide_generator/presentation_v08.py")
    source = p.read_text(encoding="utf-8")
    assert "Source-aware AI-generated lecture" in source
    assert "Instructor-reviewed outline" not in source
