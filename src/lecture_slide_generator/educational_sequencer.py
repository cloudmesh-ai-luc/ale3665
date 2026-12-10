
"""Deterministic, prerequisite-aware slide ordering."""

from copy import deepcopy
from heapq import heappop, heappush


def sequence_slides(
    slides: list[dict],
    prerequisites: dict[str, list[str]],
) -> list[dict]:
    """Order slides so prerequisites appear before dependent topics.

    Keep the first slide fixed as the presentation title.
    Preserve every slide and its source evidence.
    Never alter the caller's original slide objects.
    """

    if not slides:
        raise ValueError("The presentation has no slides.")

    original = deepcopy(slides)
    title_slide = original[0]
    content_slides = original[1:]

    titles = [slide["title"] for slide in content_slides]

    if len(titles) != len(set(titles)):
        raise ValueError("Slide titles must be unique for sequencing.")

    positions = {
        title: index
        for index, title in enumerate(titles)
    }

    known_titles = set(titles)
    unknown_dependents = set(prerequisites) - known_titles

    if unknown_dependents:
        raise ValueError(
            f"Unknown dependent slides: {sorted(unknown_dependents)}"
        )

    incoming = {title: 0 for title in titles}
    outgoing = {title: set() for title in titles}

    for title, required_before in prerequisites.items():
        for prerequisite in set(required_before):
            if prerequisite not in known_titles:
                raise ValueError(
                    f"Unknown prerequisite: {prerequisite}"
                )

            if prerequisite == title:
                raise ValueError(
                    f"Self-dependency detected: {title}"
                )

            if title not in outgoing[prerequisite]:
                outgoing[prerequisite].add(title)
                incoming[title] += 1

    # Stable topological ordering: when two topics are equally
    # eligible, preserve their original relative order.
    available = []

    for title in titles:
        if incoming[title] == 0:
            heappush(available, (positions[title], title))

    ordered_titles = []

    while available:
        _, current = heappop(available)
        ordered_titles.append(current)

        for dependent in outgoing[current]:
            incoming[dependent] -= 1

            if incoming[dependent] == 0:
                heappush(
                    available,
                    (positions[dependent], dependent),
                )

    if len(ordered_titles) != len(titles):
        raise ValueError(
            "Cyclic teaching prerequisites detected."
        )

    by_title = {
        slide["title"]: slide
        for slide in content_slides
    }

    result = [title_slide] + [
        by_title[title]
        for title in ordered_titles
    ]

    for index, slide in enumerate(result, start=1):
        slide["number"] = index

    assert len(result) == len(slides)

    return result
