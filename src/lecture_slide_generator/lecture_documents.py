"""Bounded extraction of mixed PDF and Markdown lecture documents.

Normalized documents keep the existing ``pages`` structure so the v0.7/v0.8
planner and export contract do not need to change. For Markdown only, ``page``
means a numbered text section, NOT a physical PDF page.
"""
from __future__ import annotations

from pathlib import Path

import pymupdf

MAX_FILES = 20
MAX_FILE_BYTES = 50 * 1024 * 1024  # 50 MiB per upload
MAX_TOTAL_BYTES = 100 * 1024 * 1024  # 100 MiB across all uploads
MAX_PAGES = 300  # Total physical PDF pages; Markdown has no PDF pages
MAX_CHARACTERS = 240_000  # Combined extracted text, across formats
MARKDOWN_SECTION_CHARS = 7_600  # Heading/line-aware grouping; later chunked for Qwen
MARKDOWN_EXTENSIONS = {".md", ".markdown"}
ALLOWED_EXTENSIONS = MARKDOWN_EXTENSIONS | {".pdf"}


def markdown_sections(text: str) -> list[dict]:
    """Keep Markdown source order while grouping text into bounded sections.

    Prefers splitting near headings, but also breaks up long paragraphs/lines.
    This is section numbering for traceability, not original PDF pagination.
    """
    sections: list[dict] = []
    current: list[str] = []
    length = 0

    def flush() -> None:
        nonlocal current, length
        if current:
            value = "".join(current).strip()
            if value:
                sections.append({"page": len(sections) + 1, "text": value})
        current = []
        length = 0

    for line in text.splitlines(keepends=True):
        # Long lines should not bypass the size bound.
        while len(line) > MARKDOWN_SECTION_CHARS:
            if current:
                flush()
            sections.append({
                "page": len(sections) + 1,
                "text": line[:MARKDOWN_SECTION_CHARS],
            })
            line = line[MARKDOWN_SECTION_CHARS:]
        if not line:
            continue
        # Split near major headings only when the current group is substantial.
        is_heading = line.lstrip().startswith(("# ", "## "))
        if current and (length + len(line) > MARKDOWN_SECTION_CHARS or
                        (is_heading and length >= MARKDOWN_SECTION_CHARS // 2)):
            flush()
        current.append(line)
        length += len(line)

    flush()
    return sections


def read_documents(documents: list[tuple[str, bytes]]) -> list[dict]:
    """Parse 1–20 PDFs/Markdown files, rejecting unsupported or excessive inputs.

    The returned shape is compatible with existing lecture_v07_adapter and
    lecture_workflow: ``source_id``, ``filename``, ``pages`` where each item
    has a positive ``page`` number and source text.
    """
    if not 1 <= len(documents) <= MAX_FILES:
        raise ValueError(f"Upload between 1 and {MAX_FILES} documents.")

    total_bytes = 0
    total_pages = 0
    total_characters = 0
    result: list[dict] = []

    for index, (filename, data) in enumerate(documents, 1):
        name = Path(filename).name[:120]
        suffix = Path(name).suffix.lower()
        if suffix not in ALLOWED_EXTENSIONS:
            raise ValueError(f"{name}: upload a PDF or Markdown (.md/.markdown) file.")
        if not isinstance(data, bytes):
            raise ValueError(f"{name}: invalid uploaded content.")
        if len(data) > MAX_FILE_BYTES:
            raise ValueError(f"{name}: exceeds the 50 MiB per-file limit.")
        total_bytes += len(data)
        if total_bytes > MAX_TOTAL_BYTES:
            raise ValueError("Uploads exceed the 100 MiB combined limit.")

        pages: list[dict] = []
        if suffix == ".pdf":
            if not data.startswith(b"%PDF-"):
                raise ValueError(f"{name}: invalid PDF header.")
            try:
                with pymupdf.open(stream=data, filetype="pdf") as pdf:
                    if pdf.needs_pass:
                        raise ValueError(f"{name}: protected PDF is not supported.")
                    total_pages += len(pdf)
                    if total_pages > MAX_PAGES:
                        raise ValueError(f"PDFs exceed {MAX_PAGES} pages combined.")
                    for page_number, page in enumerate(pdf, 1):
                        content = page.get_text("text", sort=True).strip()
                        if content:
                            total_characters += len(content)
                            if total_characters > MAX_CHARACTERS:
                                raise ValueError(
                                    f"Uploads exceed {MAX_CHARACTERS:,} extracted characters."
                                )
                            pages.append({"page": page_number, "text": content})
            except (pymupdf.FileDataError, pymupdf.EmptyFileError) as exc:
                raise ValueError(f"{name}: PDF cannot be opened.") from exc
            if not pages:
                raise ValueError(f"{name}: no extractable text. Scanned PDFs need OCR.")
        else:
            if b"\x00" in data:
                raise ValueError(f"{name}: invalid Markdown (binary content).")
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError as exc:
                raise ValueError(f"{name}: Markdown must use UTF-8 text.") from exc
            if not text.strip():
                raise ValueError(f"{name}: Markdown file is empty.")
            total_characters += len(text)
            if total_characters > MAX_CHARACTERS:
                raise ValueError(f"Uploads exceed {MAX_CHARACTERS:,} extracted characters.")
            pages = markdown_sections(text)
            if not pages:
                raise ValueError(f"{name}: no usable Markdown content.")

        result.append({"source_id": f"S{index}", "filename": name, "pages": pages})

    return result
