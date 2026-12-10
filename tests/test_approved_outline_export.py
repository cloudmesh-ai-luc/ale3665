
"""Verify PowerPoint content preserves the approved outline."""

from lecture_slide_generator import lecture_workflow


def test_export_preserves_approved_content(monkeypatch):
    def forbidden_model_call(*args, **kwargs):
        raise AssertionError(
            "Export must not call the language model."
        )

    monkeypatch.setattr(
        lecture_workflow,
        "_model",
        forbidden_model_call,
    )

    plan = {
        "title": "Foundations of Artificial Intelligence",
        "skill_level": "intermediate",
        "outline": [
            {
                "title": "Definition of AI",
                "points": [
                    "AI performs tasks requiring intelligent behavior."
                ],
                "source_ids": ["S1"],
                "source_pages": {"S1": [1]},
            },
            {
                "title": "Machine Learning",
                "points": [
                    "Models learn patterns from examples.",
                    "Training and evaluation use different data."
                ],
                "source_ids": ["S2"],
                "source_pages": {"S2": [1]},
            },
        ],
    }

    result = lecture_workflow.produce_content(plan)

    assert len(result["slides"]) == 3

    assert result["slides"][0]["title"] == plan["title"]

    assert result["slides"][1]["title"] == "Definition of AI"
    assert result["slides"][1]["bullets"] == [
        "AI performs tasks requiring intelligent behavior."
    ]

    assert result["slides"][2]["title"] == "Machine Learning"
    assert result["slides"][2]["bullets"] == [
        "Models learn patterns from examples.",
        "Training and evaluation use different data."
    ]
