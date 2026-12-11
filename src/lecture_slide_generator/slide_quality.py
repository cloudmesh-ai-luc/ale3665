"""Deterministic cleanup for display-ready lecture slide content.

Never invent facts or rewrite evidence quotations. Apply to presentation-facing
slide titles and points only, after LLM/source verification. Raw source text and
provenance remain unchanged.
"""
from __future__ import annotations

import html
import re
from difflib import SequenceMatcher
from .slide_quality_v3 import refine_points_v3


def display_text(value: str) -> str:
    """Remove commonplace Markdown presentation artifacts, preserving words.

    Deliberately conservative: no arbitrary HTML stripping or math rewriting.
    Code text is kept; we only drop its inline Markdown delimiters.
    """
    if not isinstance(value, str):
        return ""
    text = html.unescape(value).replace("\r\n", "\n").replace("\r", "\n")
    # Normalize a source-heading fragment embedded in a single generated point.
    # Keep the original educational statement; do not modify source quotations.
    text = re.sub(
        r"(?i)^\s*Phase Breakdown\s+#{1,6}\s+Phase\s+\d+\s*:\s*",
        "",
        text,
    )
    text = re.sub(r"(?i)\s+[—–-]\s*What it is\s*:\s*", ": ", text)
    # Preserve the words in fenced blocks, but remove fence delimiters.
    text = re.sub(r"(?m)^\s*```[^\n]*\n?", "", text)
    # Markdown link: use its visible name, not its URL (unless the label IS the URL).
    text = re.sub(r"!?\[([^\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", text)
    # Remove heading markers and initial list prefixes, not legitimate C# or math.
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s+", "", text)
    text = re.sub(r"(?m)^\s{0,3}(?:[-*+]\s+|\d+[.)]\s+)", "", text)
    # A common model artifact: a Markdown heading and its bullet squeezed onto
    # a single line, e.g. '### Containerization * What it is: ...'.
    text = re.sub(r"\s+\*\s+(?=(?:What it is|Why it matters|Key idea|Examples?|Benefits?|Risks?|Definition)\s*[:\-])", " — ", text, flags=re.I)
    text = re.sub(r"\*\*([^*\n]+)\*\*", r"\1", text)
    text = re.sub(r"__([^_\n]+)__", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)_([^_\n]+)_(?!\w)", r"\1", text)
    text = re.sub(r"`([^`\n]+)`", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def content_terms(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", value.casefold())) - {
        "and", "or", "the", "a", "an", "of", "for", "in", "on", "are", "is", "to", "with", "by", "as", "these", "this"
    }


def tidy_points(points: list[str]) -> list[str]:
    """Drop redundant bullets without adding or combining claims.

    A bullet fully covered by *several* earlier bullets is removed only when
    very little information is new; near-duplicates are removed as well.
    """
    cleaned: list[str] = []
    for point in points:
        value = display_text(point)
        if not value:
            continue
        key = " ".join(re.findall(r"\w+", value.casefold()))
        if any(key == " ".join(re.findall(r"\w+", prev.casefold())) for prev in cleaned):
            continue
        if any(SequenceMatcher(None, key, " ".join(re.findall(r"\w+", prev.casefold()))).ratio() > .94
               for prev in cleaned):
            continue
        # E.g. three separate cost-tool bullets followed by a redundant summary
        # that lists those same tools. Require >= 2 earlier bullets and at least
        # 8 content terms to avoid over-zealous trimming of concise statements.
        terms = content_terms(value)
        seen = set().union(*(content_terms(prev) for prev in cleaned)) if cleaned else set()
        new_terms = terms - seen
        if (len(cleaned) >= 2 and len(terms) >= 8
                and len(new_terms) <= 2 and len(terms & seen) / len(terms) >= .78):
            continue
        # Source-section headings sometimes leak into additional bullets.
        # Keep the two substantive points already present.
        if (len(cleaned) >= 2 and re.search(r"\bWhat it is\s*:", point, flags=re.I)
                and re.search(
                    r"^\s*(?:Phase\s+\d+|Phase\s+Breakdown\s+#{1,6}\s+Phase\s+\d+|(?:Characteristics|Details|Overview)\b)",
                    point, flags=re.I)):
            continue
        # Remove a heavily overlapping restatement without changing claims.
        if any(len(terms & content_terms(previous)) >= 8
               and len(terms - content_terms(previous)) <= 3
               and len(terms & content_terms(previous)) / len(terms) >= .75
               for previous in cleaned):
            continue
        cleaned.append(value)
    return refine_points_v3(cleaned)


def tidy_outline(plan: dict) -> dict:
    """Clean only display fields; source IDs, sections and warnings are retained."""
    for index, item in enumerate(plan.get("outline", []), start=2):
        item["title"] = display_text(item.get("title", ""))
        item["points"] = tidy_points(item.get("points", []))
        if not item["title"] or not item["points"]:
            raise ValueError(f"Slide {index} has no usable source-grounded content after cleanup.")
        item["points"] = item["points"][:4]
    return plan
