"""Offline PDF + Markdown regression checks; no Ollama or cloud credentials."""
from io import BytesIO

import pymupdf
import pytest
from fastapi.testclient import TestClient

from lecture_slide_generator import lecture_documents as documents
from lecture_slide_generator import lecture_routes as routes
from lecture_slide_generator.main import app


def make_pdf(text="PDF content: public cloud vs private cloud.") -> bytes:
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((70, 70), text)
    payload = pdf.tobytes()
    pdf.close()
    return payload


def test_reads_pdf_and_markdown_together():
    result = documents.read_documents([
        ("lecture.pdf", make_pdf()),
        ("privacy.MD", b"# Privacy\nEncryption protects cloud data.\n"),
        ("network.markdown", b"# Networking\nA virtual network separates resources.\n"),
    ])
    assert [x["source_id"] for x in result] == ["S1", "S2", "S3"]
    assert [x["filename"] for x in result] == ["lecture.pdf", "privacy.MD", "network.markdown"]
    assert all(x["pages"] and x["pages"][0]["page"] == 1 for x in result)


def test_markdown_sections_preserve_full_source_in_order():
    source = "# Cloud Basics\n" + "Cloud systems use virtualized resources.\n" * 300
    result = documents.read_documents([("cloud.md", source.encode("utf-8"))])[0]
    assert len(result["pages"]) >= 2
    assert [p["page"] for p in result["pages"]] == list(range(1, len(result["pages"]) + 1))
    # Blank boundary whitespace can be normalized; no content is omitted.
    normalized = lambda s: " ".join(s.split())
    assert normalized("\n".join(p["text"] for p in result["pages"])) == normalized(source)


def test_rejects_non_pdf_and_invalid_markdown():
    with pytest.raises(ValueError, match="invalid PDF header"):
        documents.read_documents([("bad.pdf", b"not a pdf")])
    with pytest.raises(ValueError, match="UTF-8"):
        documents.read_documents([("bad.md", b"\xff\xfe")])
    with pytest.raises(ValueError, match="binary"):
        documents.read_documents([("bad.md", b"abc\x00def")])
    with pytest.raises(ValueError, match="empty"):
        documents.read_documents([("empty.markdown", b"  \n")])
    with pytest.raises(ValueError, match="PDF or Markdown"):
        documents.read_documents([("config.py", b"print('x')")])


def test_enforces_limits_without_allocating_50_mib(monkeypatch):
    monkeypatch.setattr(documents, "MAX_FILE_BYTES", 8)
    with pytest.raises(ValueError, match="per-file limit"):
        documents.read_documents([("oversized.md", b"123456789")])
    monkeypatch.setattr(documents, "MAX_FILE_BYTES", 100)
    monkeypatch.setattr(documents, "MAX_TOTAL_BYTES", 14)
    with pytest.raises(ValueError, match="combined limit"):
        documents.read_documents([("one.md", b"First doc"), ("two.md", b"Second doc")])


def test_api_rejects_oversized_upload(monkeypatch):
    monkeypatch.setattr(routes, "MAX_FILE_BYTES", 8)
    with TestClient(app) as client:
        response = client.post("/api/lecture/outline", data={
            "title": "Cloud", "skill_level": "advanced", "slide_count": "2"
        }, files={"files": ("lecture.md", b"123456789", "text/markdown")})
    assert response.status_code == 413
    assert "50 MiB" in response.json()["detail"]


def test_api_accepts_markdown_with_mocked_planner(monkeypatch):
    def fake_outline(docs, title, level, count):
        parsed = documents.read_documents(docs)
        assert parsed[0]["filename"] == "lecture.md"
        return {
            "title": title, "skill_level": level,
            "sources": [{"source_id": "S1", "filename": "lecture.md"}],
            "outline": [{"title": "Cloud Types", "points": ["Public and private clouds have different governance models."],
                         "source_ids": ["S1"], "source_pages": {"S1": [1]}}],
            "quality_warnings": [],
        }
    monkeypatch.setattr(routes, "create_outline", fake_outline)
    with TestClient(app) as client:
        response = client.post("/api/lecture/outline", data={
            "title": "Cloud Fundamentals", "skill_level": "advanced", "slide_count": "2"
        }, files={"files": ("lecture.md", b"# Cloud Types\nPublic and private clouds.\n", "text/markdown")})
    assert response.status_code == 200, response.text
    assert response.json()["sources"][0]["filename"] == "lecture.md"


def test_api_rejects_combined_upload_limit(monkeypatch):
    monkeypatch.setattr(routes, "MAX_TOTAL_BYTES", 20)
    with TestClient(app) as client:
        response = client.post("/api/lecture/outline", data={
            "title": "Cloud", "skill_level": "advanced", "slide_count": "3"
        }, files=[("files", ("a.md", b"# Twelve chars", "text/markdown")),
                 ("files", ("b.md", b"# Another dozen", "text/markdown"))])
    assert response.status_code == 413
    assert "100 MiB" in response.json()["detail"]


def test_export_marks_markdown_section_and_pdf_page():
    plan = {
        "title": "Cloud Computing", "skill_level": "advanced",
        "sources": [{"source_id": "S1", "filename": "cloud.md"},
                    {"source_id": "S2", "filename": "network.pdf"}],
        "outline": [
            {"title": "Cloud models", "points": ["Cloud computing offers on-demand resources."],
             "source_ids": ["S1"], "source_pages": {"S1": [2]}},
            {"title": "Networking", "points": ["Virtual networks isolate resources."],
             "source_ids": ["S2"], "source_pages": {"S2": [3]}},
        ],
    }
    with TestClient(app) as client:
        response = client.post("/api/lecture/export", json=plan)
    assert response.status_code == 200, response.text[:200]
    from pptx import Presentation
    pres = Presentation(BytesIO(response.content))
    content = [shape.text for s in list(pres.slides)[1:] for shape in s.shapes if shape.has_text_frame]
    assert any("cloud.md sec.2" in txt for txt in content)
    assert any("network.pdf p.3" in txt for txt in content)
