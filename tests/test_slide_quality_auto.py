"""Regression checks for automatic, no-manual-edit presentation cleanup."""
from lecture_slide_generator.slide_quality import display_text, tidy_points, tidy_outline
from lecture_slide_generator.lecture_workflow import produce_content
from lecture_slide_generator.planner_v07 import TeachingUnit
from lecture_slide_generator.quality_selector_v08 import select_teaching_units


def test_clean_markdown_heading_and_label():
    raw = "### Containerization (2013–Present) * What it is: **Portable** app packaging."
    cleaned = display_text(raw)
    assert "###" not in cleaned and "**" not in cleaned
    assert "Portable" in cleaned and "Containerization" in cleaned
    assert "What it is" in cleaned


def test_clean_markdown_list_link_and_code():
    assert display_text("- **Cloud:** [AWS](https://aws.amazon.com) uses `EC2`.") == "Cloud: AWS uses EC2."
    assert display_text("C# integrates with 0.0.0.0/0") == "C# integrates with 0.0.0.0/0"


def test_remove_duplicate_and_redundant_summary_points():
    points = [
        "AWS Cost Explorer",
        "Azure Cost Management",
        "GCP Billing Reports",
        "- **Cost visibility tools:** AWS Cost Explorer, Azure Cost Management, GCP Billing Reports.",
    ]
    assert tidy_points(points) == points[:3]


def test_outline_cleaning_keeps_citations_intact():
    plan = {
        "outline": [{
            "title": "## Cost Management",
            "points": ["- **AWS Cost Explorer**", "- **AWS Cost Explorer**"],
            "source_ids": ["S1"],
            "source_pages": {"S1": [7]},
        }]
    }
    cleaned = tidy_outline(plan)
    assert cleaned["outline"][0]["title"] == "Cost Management"
    assert cleaned["outline"][0]["points"] == ["AWS Cost Explorer"]
    assert cleaned["outline"][0]["source_pages"] == {"S1": [7]}


def test_export_cleaner_without_model_call():
    data = produce_content({
        "title": "Cloud Computing",
        "outline": [{"title": "## Pricing", "points": ["**Pay as you go**", "**Pay as you go**"]}],
    })
    assert data["slides"][1]["title"] == "Pricing"
    assert data["slides"][1]["bullets"] == ["Pay as you go"]


def test_selector_prefers_section_diversity_when_available():
    def unit(title, page):
        return TeachingUnit(title=title, objective=f"Explain {title}",
            points=(f"The lecture explains {title} with specific mechanisms and examples.",),
            source_id="S1", source_page=page, category="definition",
            evidence=f"Text supporting the concept {title} in the lecture.")
    choices = [unit("Compute Virtualization", 1), unit("Resource Pooling", 1),
               unit("Consumption Billing", 1), unit("Subnet Routing", 2),
               unit("Encryption at Rest", 3)]
    selected = select_teaching_units(choices, ["S1"], 4)
    assert len(selected) == 3
    assert len({u.source_page for u in selected}) >= 2
