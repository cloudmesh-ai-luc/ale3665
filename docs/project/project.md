<!-- Auto-generated from project/project.md; keep the canonical report in project/. -->

# AI-Powered Lecture Slide Generator

## Source-Grounded Educational Content Generation with Open-Weight LLMs and Multicloud Deployment

**Final Technical Project Report — Cloud Computing, AI & DevOps**

| Project information | Details |
|---|---|
| **Author** | Alessandra Vellucci Solari |
| **Course** | Cloud Computing, AI & DevOps |
| **Instructor** | Professor Gregor von Laszewski |
| **Project type** | Individual applied AI and software engineering project |
| **Repository** | [cloudmesh-ai-luc/ale3665](https://github.com/cloudmesh-ai-luc/ale3665) |
| **Final application configuration** | Lecture planner v0.7; quality, sequencing, and design v0.8 |
| **Evaluation date** | December 9, 2026 (Chicago); December 10, 2026 (UTC) |
| **Project outcome** | Four of four infrastructure environments passed the complete PDF-to-PowerPoint smoke test |
| **Original midterm deliverable** | [midterm.md](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/midterm.md) |

> **Project outcome.** This work delivers a source-aware, instructor-reviewable PDF-to-PowerPoint application and demonstrates functional portability across four VM environments. Its application layer runs on the VMs while Qwen2.5:7B inference is served separately through a Windows-hosted Ollama endpoint. The evaluation and supporting evidence are discussed in Section 9 and documented in Appendix A.

---

## Abstract

Preparing lecture presentations from technical reading materials is a demanding process involving extraction, selection, sequencing, fact checking, instructional design, and visual presentation. A direct prompt to a large language model may produce a superficially plausible deck while repeating concepts, omitting material, failing to represent all documents, or introducing unsupported details. The **AI-Powered Lecture Slide Generator** addresses these problems through a modular, source-aware workflow that separates generative extraction from deterministic validation and instructor approval.

The system provides a browser interface and REST API implemented with **FastAPI**. It extracts page-level text from PDFs using **PyMuPDF**, requests structured teaching-unit candidates from **Qwen2.5:7B through Ollama**, verifies evidence excerpts against the source text, and applies rule-guided filtering, source balancing, instructional sequencing, and conservative enrichment. The instructor can review the proposed outline before an editable presentation is constructed using **python-pptx**. The application also supports a separate topic-driven generation endpoint.

The project evaluates application portability across a local Multipass VM, Jetstream2 OpenStack, Amazon EC2, and Google Compute Engine. The same source-grounded request passed the end-to-end validation procedure on all four environments, including source-coverage and PowerPoint-export checks. The findings establish feasibility for the tested workload, not controlled cross-provider performance superiority or independent cloud-hosted model inference. Detailed per-provider timings, status codes, and other verification measurements appear in Appendix A. This implementation integrates AI, cloud architecture, secure networking, and automated software verification.

**Keywords:** educational AI; lecture synthesis; source grounding; instructional design; Qwen2.5; Ollama; FastAPI; PyMuPDF; python-pptx; OpenStack; Multipass; AWS; Google Cloud; DevOps.

---

## 1. Introduction

### 1.1 Problem and motivation

Educators often develop lecture decks from multiple sources, including articles, textbooks, reading packets, and prior lecture notes. A usable presentation is not simply a shorter document. It should communicate learning objectives, prioritize essential concepts, introduce prerequisites before advanced ideas, include enough supporting evidence to be credible, and balance material across the assigned readings.

General-purpose LLMs can assist with summarization and prose generation, but a single unconstrained request to “create slides from these documents” has several weaknesses:

- **Unsupported statements:** fluent outputs may contain claims that are not actually supported by the uploaded material.
- **Source imbalance:** the model may overemphasize one PDF while neglecting others.
- **Concept repetition:** similar ideas may occupy multiple slides under different titles.
- **Weak teaching order:** examples, failure modes, or ethical implications may appear before foundational definitions.
- **Quantity mismatch:** a generated outline may contain fewer or more slides than requested.
- **Limited reviewability:** an opaque generation step makes it difficult to inspect and correct the plan before rendering.

This project treats these problems as **software and instructional-design constraints**, rather than assuming that a more elaborate prompt alone will solve them.

### 1.2 Guiding engineering question

> Can an instructor-reviewable, source-grounded AI pipeline reliably transform multiple text-based lecture PDFs into a presentation with an enforced slide count and source coverage, while the same application is functionally portable across four virtual-machine infrastructure providers?

The answer supported by the completed evidence is **yes for the documented three-PDF, 12-slide workload**. The evidence does not imply that every conceivable PDF, academic subject, or slide count has been validated.

### 1.3 Project goals and evaluated outcomes

| Goal | Delivered capability or evidence | Status |
|---|---|---|
| Process multiple source PDFs | Page-aware text extraction, source IDs, validation and chunking | Implemented; three PDFs verified end-to-end |
| Use an open-weight LLM | Qwen2.5:7B served through Ollama | Verified in the generation workflow |
| Generate editable teaching outlines | Structured API response and instructor workspace | Verified |
| Improve grounding and traceability | Evidence excerpts, source/page associations and slide footers | Implemented with documented limits |
| Avoid repeated or superficial slides | v0.8 candidate filtering, deduplication and scoring | Implemented and regression-tested |
| Enforce slide count and input-source coverage | Planner and API invariants; smoke checks | 12 slides/three sources in four provider tests |
| Improve teaching progression | Stage-aware sequencing with validated LLM suggestions | Implemented and regression-tested |
| Export PowerPoint | Deterministic python-pptx renderer | Four successful exports |
| Run on Multipass, Jetstream2, AWS and GCP | Repeated deployment of a common application snapshot | **4/4 functional tests passed** |
| Establish a reproducible test record | pytest, JSON smoke reports and documented procedures | 46 local tests passed; four provider reports committed |
| Quantify learning gains or factual correctness | Expert annotation, human evaluation, benchmark datasets | Not established by current tests |

The original proposed goals and their midterm context remain in [**midterm.md**](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/midterm.md). This final report distinguishes the implemented and tested capabilities from future work.

---

## 2. Functional Scope and User Workflow

### 2.1 Main demonstrated workflow

The principal final-project workflow is a **multi-PDF, staged lecture-generation workspace**:

1. The educator opens the browser workspace at `/lecture-workspace`.
2. The educator uploads one or more valid, text-based lecture PDFs.
3. The educator specifies a title, audience level (`beginner`, `intermediate`, or `advanced`), and requested number of slides.
4. The application extracts source text and requests structured teaching-unit candidates from Qwen.
5. Deterministic rules validate evidence, filter duplicate and weak units, and organize a source-balanced outline.
6. The educator inspects the outline and its source associations; optional refinement suggestions may be reviewed.
7. The approved outline is converted to an editable `.pptx` presentation.
8. The exported content slides include source-material attribution footers.

The application also provides a **topic-driven generation endpoint** and a legacy direct multi-PDF endpoint. Those functions are part of the codebase, but the four reported full smoke tests specifically exercised the **staged PDF outline-and-export workflow**.

### 2.2 Input and output boundaries

The staged workflow's limits are defined in `lecture_workflow.py` and `lecture_routes.py`.

| Constraint | Staged workflow limit | Engineering purpose |
|---|---:|---|
| Uploaded documents | 1–20 PDFs | Bound request complexity |
| Individual file size | 10 MiB | Avoid unbounded uploads |
| Aggregate PDF pages | 300 | Bound extraction work |
| Extracted characters | 240,000 | Bound text processing |
| Text sections | 65 | Limit sequential inference workload |
| Requested slides | At least document count + 1, up to 60 | Reserve title and ensure source representation |
| Audience levels | 3 | Adapt instructional framing |
| Teaching points | 1–4 per content slide in the validated plan | Maintain readable, bounded content |

These are **code limits rather than experimentally established capacity guarantees**. The separately implemented `/generate-from-pdfs` route has a narrower contract of 1–5 PDFs and 2–30 slides. The successful cross-cloud workload used three PDFs and 12 slides.

### 2.3 Intended user value

The system reduces the mechanical steps involved in converting readings into slide structures, while allowing the educator to retain the final editorial decision. Its value proposition is **assisted lecture preparation with explicit constraints**, not autonomous certification of educational accuracy.

---

## 3. System Architecture

### 3.1 Architectural approach

The application is a **modular Python web service with a remote inference dependency**. The web server performs request validation, document processing, teaching-unit selection, sequencing and file generation. The language model is called through a configurable Ollama HTTP endpoint. This separation makes the application deployable on small VMs without installing a 7-billion-parameter model locally on every instance.

The key boundary is between **probabilistic model proposals** and **deterministic Python checks**. Qwen proposes structured teaching content and may suggest an ordering; the application verifies the response schema, source coverage, content quantity and key ordering constraints. The educator remains responsible for approving the plan.

### 3.2 End-to-end processing diagram

```mermaid
flowchart TD
    U[Educator / browser workspace] --> A[FastAPI application]
    A --> V[Input validation and PDF intake]
    V --> P[PyMuPDF page-level text extraction]
    P --> C[Bounded source-aware chunking]
    C --> Q[Qwen2.5:7B: candidate teaching units]
    Q --> E[Exact evidence-span and schema validation]
    E --> S[v0.8 quality selection and source coverage]
    S --> D[Source-page detail enrichment]
    D --> O[Instructional sequencing and constraints]
    O --> R[Reviewable outline / source associations]
    R --> H[Instructor approval or optional edits]
    H --> X[python-pptx deterministic renderer]
    X --> F[Editable PPTX with attribution footers]
    Q -. Ollama API over SSH tunnel .-> W[Windows-hosted Ollama inference service]
```

The diagram is logical: the Windows-hosted Ollama service is external to each cloud VM, even when the remote application sees its forwarded endpoint as `127.0.0.1:11434`.

### 3.3 Technology stack

| Subsystem | Implementation | Responsibility |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | PDF upload, settings, outline review and download |
| Backend/API | FastAPI and Uvicorn | Input handling, response schemas and orchestration |
| Validation | Pydantic v2 | Validate source references and outline shape |
| Document extraction | PyMuPDF | Read selectable text and preserve page references |
| AI model | Qwen2.5:7B via Ollama | Structured content extraction and optional pedagogical ordering |
| Teaching pipeline | Python modules, v0.7/v0.8 | Deduplicate, select, enrich and sequence teaching concepts |
| Presentation export | python-pptx | Generate editable 16:9 PowerPoint files |
| Application host | Ubuntu 24.04 VMs | Consistent Python runtime across four providers |
| Model connectivity | SSH port forwarding | Keep application/model API ports private |
| Testing | pytest and provider-neutral smoke runner | Unit, API contract and end-to-end checks |
| Source control | Git and GitHub | Version history, evidence and release documentation |

The FastAPI package declares application metadata version `0.1.0` in `main.py`; **v0.8** refers specifically to the lecture-quality and design pipeline selected through environment variables, not a published semantic-version package release.

### 3.4 Principal source modules

| File | Main responsibility |
|---|---|
| [`main.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/main.py) | FastAPI entry point; health, topic and direct-PDF routes |
| [`lecture_routes.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/lecture_routes.py) | Staged PDF outline and PowerPoint export endpoints |
| [`lecture_workflow.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/lecture_workflow.py) | PDF limits, parsing, planner selection and approved-content transformation |
| [`teaching_unit_extractor.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/teaching_unit_extractor.py) | Passage chunking, Qwen calls and evidence checking |
| [`planner_v07.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/planner_v07.py) | TeachingUnit model, deduplication and slide-count guarantees |
| [`lecture_v07_adapter.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/lecture_v07_adapter.py) | Connect extraction and quality pipeline to the API's plan format |
| [`quality_selector_v08.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/quality_selector_v08.py) | Balanced source selection, rejection of repeats and weak candidates |
| [`depth_v08.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/depth_v08.py) | Conservative enrichment from cited source pages |
| [`sequencing_v08.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/sequencing_v08.py) | Instructional-stage ordering, guarded prerequisites and fallbacks |
| [`refinement.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/refinement.py) | Advisory overlap/title changes requiring educator review |
| [`generator.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/generator.py) | Presentation entry point and design-configuration selection |
| [`presentation_v08.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/presentation_v08.py) | Content-aware PowerPoint layouts |
| [`llm.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/llm.py) | Configurable Ollama endpoint and direct topic-generation workflow |
| [`deploy/provider_smoke.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/provider_smoke.py) | Common HTTP, PDF outline and PPTX verification protocol |
| [`tools/audit_pptx.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/tools/audit_pptx.py) | Local presentation structure and source-footer inspection |

---

## 4. AI Pipeline and Algorithms

### 4.1 Source ingestion and traceability

Each uploaded PDF is checked for a PDF header, acceptable file size, extractable pages and valid text content. The application rejects protected, unreadable and image-only documents lacking selectable text, rather than pretending to have processed them. Each source is assigned a request-local identifier such as `S1`, `S2`, or `S3`, and page numbers are retained.

In the v0.7 teaching-unit extractor, text is divided into **3,800-character chunks with 250 characters of overlap**. Overlap reduces the chance that a definition is split across two model requests, while the maximum section count limits inference work.

The application does not intentionally persist uploaded PDFs to a document database; that should not be interpreted as an independently audited end-to-end privacy or retention guarantee covering every hosting component.

### 4.2 Structured teaching-unit representation

Instead of immediately asking Qwen for slides, the pipeline constructs a set of **teaching units**. Each unit has one specific topic, its learning objective, a small set of teaching points, a pedagogical category and source evidence.

```python
TeachingUnit(
    title="Introduction to Model Evaluation",
    objective="Distinguish training and evaluation behavior",
    points=("A supported teaching point", "Another supported teaching point"),
    source_id="S2",
    source_page=4,
    category="evaluation",
    evidence="An exact quotation copied from the source passage."
)
```

*This is an illustrative record format, not a quotation from a submitted PDF.*

The extractor recognizes categories such as **foundation, definition, comparison, mechanism, example, application, evaluation, ethics, and summary**. This intermediate representation makes selection, ordering and provenance independently testable.

### 4.3 Grounding checks

The model is prompted to produce JSON and copy a short **contiguous evidence excerpt** from the passage being analyzed. The Python validator checks that the result is structurally valid and that the normalized excerpt can be found in the original passage. Candidate units without adequate evidence or teaching fields are rejected.

This is a useful guardrail against obviously unsupported citation strings, but **an exact evidence substring is not proof that the associated paraphrase or conclusion is correct**. A copied sentence can still be misinterpreted. Instructor review is therefore an explicit part of the workflow.

The source text is labeled as untrusted data in the model prompt. This helps distinguish document content from developer instructions but does not constitute a complete prompt-injection defense.

### 4.4 Candidate filtering, deduplication and selection

The quality selector performs several deterministic operations:

1. Normalize teaching points to detect repeated units, including identical point sets under different titles.
2. Filter overt slide-author instructions that are not genuine lecture topics.
3. Detect strong title or content similarity using normalized tokens, Jaccard overlap and sequence similarity.
4. Reserve at least one eligible unit for **every uploaded PDF**.
5. Prefer substantive units, foundational coverage and a diverse mix of lecture stages while discouraging overrepresentation of a single source.
6. Select exactly the necessary number of content units or report that the available distinct evidence is insufficient.

For token sets \(A\) and \(B\), the implementation uses the familiar Jaccard similarity:

\[
J(A,B)=\frac{|A\cap B|}{|A\cup B|}
\]

The exact thresholds and additional checks are encoded in [`quality_selector_v08.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/src/lecture_slide_generator/quality_selector_v08.py). The scoring function is **a handcrafted engineering heuristic**, not a trained model or a validated measure of educational quality.

If a lecture requests **N slides**, the planner must provide **N − 1 distinct content units** plus the title slide. When it cannot do so, it raises an insufficient-content error rather than inventing filler slides.

### 4.5 Conservative source-based depth enrichment

Selected units may have too little detail for a useful lecture slide. The depth module addresses this by searching the **same cited source page** for related sentences near the evidence quotation. Candidate additions must pass lexical relevance, format and duplication tests. The function preserves existing points and adds only literal source sentences, up to the configured content limit.

This trades creativity for traceability. It avoids generating entirely new details during the enrichment step, but may omit useful paraphrases or select nearby text whose educational relevance still requires human judgment.

### 4.6 Pedagogical ordering

The instructional sequencer organizes concepts into stages:

```text
Foundations → Core concepts → Methods → Failure modes → Evaluation
            → Applications → Deployment → Responsible use → Synthesis
```

Qwen may suggest stages, a complete ordering and limited prerequisites. The application validates the proposed titles and dependencies and prevents model suggestions from moving unambiguous topics into inappropriate stages. For example, foundational definitions should precede specialized methods, and incident response should not become the opening definition of a subject.

If a proposed ordering is malformed or its dependencies are inconsistent, the system falls back to **deterministic stage-based sequencing**. All chosen slide content is retained. The implementation does not claim to discover a universally optimal curriculum order.

### 4.7 Instructor approval and advisory refinement

The outline is returned as structured data that includes **slide title, teaching points, source identifiers and source pages**. The separate `/api/lecture/refine` endpoint can produce advisory proposals about possibly duplicated slides or imprecise titles. The instructor decides whether to apply them. Proposed mergers preserve distinct listed points and source identifiers where possible.

The refinement module does not have access to the complete original PDF during a suggestion request, so its recommendations **must not be treated as independent factual verification**.

### 4.8 PowerPoint composition

The approved plan is rendered using **python-pptx**, without asking the model to write PowerPoint XML or alter the approved content. The v0.8 renderer uses a 16:9 canvas and selects layouts by content shape:

- a prominent **key-idea** card when a slide has one substantive point;
- numbered **workflow** steps for procedural material;
- multi-column **comparison or concept cards** for several related points;
- consistent typography, visual hierarchy, section identifiers and slide numbers.

The export route appends a small **source-material footer** to content slides with available document names and page references. The final PPTX is editable in ordinary presentation software. A source footer provides traceability, not a peer-reviewed factual citation.

---

## 5. API Design and Data Contracts

### 5.1 API endpoints

| Method | Route | Role | Covered by the four full smoke tests? |
|---|---|---|---|
| GET | `/` | Redirect to the lecture workspace | Not separately recorded |
| GET | `/health` | Process health response | **Yes** |
| GET | `/lecture-workspace` | Serve the browser interface | **Yes** |
| POST | `/api/lecture/outline` | Build source-associated outline from PDFs | **Yes** |
| POST | `/api/lecture/export` | Render the supplied plan into PPTX | **Yes** |
| POST | `/api/lecture/refine` | Offer optional outline refinements | Implemented, not part of full provider smoke |
| POST | `/generate` | Direct topic-based presentation generation | Implemented, not part of full provider smoke |
| POST | `/generate-from-pdfs` | Legacy direct multi-PDF generation | Implemented, not part of full provider smoke |

### 5.2 Outline data model

The staged API returns a `Plan` object. The representative structure below is **illustrative**, not a transcript of a model output:

```json
{
  "title": "Foundations of Artificial Intelligence",
  "skill_level": "advanced",
  "sources": [
    {"source_id": "S1", "filename": "Lecture_01.pdf"},
    {"source_id": "S2", "filename": "Lecture_02.pdf"}
  ],
  "outline": [
    {
      "title": "Fundamental Concepts",
      "points": ["Source-grounded teaching point one", "Source-grounded teaching point two"],
      "source_ids": ["S1"],
      "source_pages": {"S1": [2]}
    }
  ],
  "quality_warnings": []
}
```

Pydantic validation enforces valid audience levels, unique source IDs, known references, nonempty outline content and representation of each listed input source. The actual successful end-to-end requests returned **11 content slides plus one title slide**, with all three test PDFs represented across the outline.

### 5.3 Error handling and contract integrity

Client-side validation errors are returned for invalid document types, file sizes, slide counts and related constraints. Problems with model communication or export are logged and returned as generation failures. The provider smoke runner checks **more than `/health`**: it requires a valid outline, expected slide count, source coverage and a structurally recognizable PPTX export.

---

## 6. Open-Weight Model Integration

### 6.1 Model and inference interface

The selected model is **Qwen2.5:7B**, served with Ollama. The relevant runtime configuration is:

```bash
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:7b
LECTURE_PLANNER=v07
LECTURE_QUALITY=v08
LECTURE_DESIGN=v08
```

The source-extraction workflow requests non-streaming, JSON-formatted responses with a low temperature and a context configuration of 8,192 tokens. The independent topic-prompt route has its own prompt and generation settings. Model outputs are validated as data; JSON formatting is requested but not blindly assumed.

### 6.2 Why inference was separated from the application

Some tested VM types have approximately **1 GiB RAM**, which is appropriate for the lightweight web application but not for running a 7B-parameter language model locally under the same constraints. Instead:

- **Application plane:** FastAPI, PDF processing, lecture-quality logic and PPTX export run on the chosen VM.
- **Inference plane:** Windows-hosted Ollama runs Qwen2.5:7B.
- **Connectivity plane:** authenticated SSH tunnels connect the VM's local Ollama endpoint to the Windows service.

This architecture makes one application build usable across several infrastructure targets. The operational cost is dependence on the Windows machine, its model process, network connectivity and an active tunnel. The four-cloud result **must not be interpreted as four independently hosted model inference deployments**.

---

## 7. Multicloud Infrastructure and Deployment

### 7.1 Infrastructure profiles

| Environment | Provider / role | Tested machine | Inference location |
|---|---|---|---|
| **Multipass** | Local VM baseline | Ubuntu 24.04, 2 vCPU, 2 GiB RAM, 15 GB disk | Windows Ollama through SSH forwarding |
| **Jetstream2** | Research-cloud OpenStack | Ubuntu 24.04, `m3.small`, 2 vCPU, 6 GiB RAM, 20 GB disk | Windows Ollama through SSH reverse tunnel |
| **AWS EC2** | Public-cloud deployment, `us-east-2` (Ohio) | Existing Ubuntu 24.04 `t3.micro`, 2 vCPU, approximately 1 GiB RAM | Windows Ollama through SSH reverse tunnel |
| **Google Cloud** | Compute Engine, `us-central1-a` (Iowa) | Ubuntu 24.04 `e2-micro`, approximately 1 GiB RAM, 15 GB standard disk | Windows Ollama through SSH reverse tunnel |

These environments are **not hardware-matched benchmark subjects**; instance types, memory, cloud networks and boot disks differ.

### 7.2 Actual deployment approach

The four live deployments used a common pattern:

1. Authenticate to the infrastructure provider with its appropriate account and CLI.
2. Create or select a suitable Ubuntu VM.
3. Configure SSH keys and restrict ingress to authorized clients.
4. Transfer a committed application snapshot using Git archive and secure copying.
5. Create a Python virtual environment and install `deploy/requirements.runtime.txt`.
6. Start FastAPI/Uvicorn, with systemd used for the cloud-hosted application services.
7. Bind the application service to the VM loopback interface.
8. Establish local forwarding for browser/HTTP testing and reverse forwarding for Ollama.
9. Verify application health **and** that the remote VM can reach the intended Qwen model.
10. Execute `deploy/provider_smoke.py --full` and commit the JSON evidence.

The repository also contains a Dockerfile and Compose configuration. **The recorded four-provider tests used Python-based deployments, not four independently verified Docker Compose deployments.**

### 7.3 Cloudmesh AI VM versus lecture-application testing

The broader course included Cloudmesh AI VM provider diagnostics and infrastructure code contributions. For this final project, provider-native tools—Multipass, the OpenStack CLI, AWS CLI and `gcloud`—were used to provision or access application hosts, while a **single application-specific smoke runner** verified the generation workflow.

A successful Cloudmesh provider test or VM doctor check is different from a successful lecture-generator test. The evidence reported here is based on the **actual PDF-to-PPTX application requests**, not merely on being able to create a VM or connect over SSH.

### 7.4 Security measures

- FastAPI ran on `127.0.0.1:8000` within each remote VM.
- Ollama was accessed through loopback and SSH reverse tunneling rather than a public inference port.
- Provider firewall or security-group rules restricted SSH ingress.
- OpenStack application credentials, AWS identity material, Google Cloud authorization files and SSH private keys were kept out of the committed repository.
- The Google VM used a custom VPC/subnet and a restricted SSH firewall rule.
- Source-PDF text was treated as untrusted data in extraction prompts.

This was an appropriately restricted academic demonstration; it was **not** a formal penetration test, third-party security audit or production compliance certification.

---

## 8. Verification Methodology

### 8.1 End-to-end test protocol

The same provider-neutral runner performed the following steps for each VM:

1. `GET /health` — require HTTP 200.
2. `GET /lecture-workspace` — require HTTP 200.
3. `POST /api/lecture/outline` — submit **three text-based PDFs**, `advanced` audience, and **12 requested slides**.
4. Confirm a successful outline response, **11 content slides plus the title slide**, and **three represented source IDs**.
5. `POST /api/lecture/export` with the structured outline.
6. Confirm HTTP 200, check key PPTX/OOXML structures and count **12 slide XML members**.
7. Write a JSON record with provider, UTC timestamp, per-stage duration and success/failure.

This protocol tests a real application request, not merely the server process. It does not automatically inspect the pedagogical meaning of every slide.

### 8.2 Automated regression tests

From the repository root, the following command returned **46 passed**:

```bash
PYTHONPATH=src python -m pytest -q tests/
```

The regression suite includes tests for schema constraints, source balancing, duplicate rejection, insufficient-content handling, quality selection, stage-order preservation, malformed model response fallback, deterministic PPTX content retention and the smoke-runner contract. Some tests use offline fixtures or a local fake HTTP server; **46 passing tests does not mean 46 real cloud deployments**.

A separately generated 12-slide local deck was also inspected with `tools/audit_pptx.py`, with **zero structural warnings** reported. The audit detects certain missing text, brief content and source-footer issues; it is **not** an independent fact checker.

---

## 9. Experimental Results

### 9.1 End-to-end functional findings

All four deployments completed the same three-PDF, Advanced-audience, 12-slide
workflow successfully. Each provider returned successful health, workspace,
outline-generation, and export responses. The exported PowerPoint files retained
the requested slide count, and all three documents were represented in the outline.
These observations demonstrate functional portability for the tested configuration.
The per-provider status codes, slide counts, file sizes, and timing measurements
are reported in **Appendix A** and retained in the original JSON evidence files.

### 9.2 Runtime characteristics

Outline generation took approximately 50–57 seconds in these single observed
runs; deterministic PowerPoint export completed in less than one second for each.
Those differences are descriptive rather than comparative benchmarks because
all four applications depended on a common, externally hosted Windows Ollama
inference service. **Appendix A** provides the exact measurements and aggregate
verification totals.

### 9.3 Interpretation and threats to validity

**What the evidence supports:** the tested application succeeded across four infrastructure environments; each provider returned the expected HTTP responses, source coverage, slide count and structurally recognizable PPTX content.

**What the evidence does not support:** a claim that Jetstream2 is fundamentally faster than AWS, that all generated teaching claims are factual, that every configuration limit has been stress-tested, or that the VMs ran Qwen independently.

Major confounding variables include shared model hosting, Ollama warm/cold state, tunnel overhead, different VM sizes, network jitter and lack of repeated trials. The four timings should therefore be interpreted as **operational observations validating functional portability**, not as an experimental ranking of cloud performance.

### 9.4 Comparison with original midterm ambitions

The midterm proposal included broader targets, such as larger document batches, diverse lecture topics, quantified essential-concept coverage and performance/resource analyses. The verified four-provider smoke tests used **three PDFs and one common request configuration**. They **do not establish** achievement of all earlier targets. This distinction is intentional and preserves the integrity of the final evaluation.

---

## 10. DevOps, Reproducibility, and Maintainability

### 10.1 Version control and traceable evidence

The development history records the v0.8 quality improvements, additional regression tests, stabilization of deployment scripts, and individual successful cloud provider reports. The work is organized into application source, tests, deployment configuration, project documentation and machine-readable results.

Committing separate reports helps reviewers verify actual outcomes instead of relying on screenshots or verbal claims. Each report contains a test timestamp, provider label, HTTP checks, durations, output size and final status.

### 10.2 Shared configuration and dependencies

The common Python dependencies are defined in [`deploy/requirements.runtime.txt`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/requirements.runtime.txt). Application behavior is controlled through explicit environment variables rather than modifying source code for each cloud:

```bash
LECTURE_PLANNER=v07
LECTURE_QUALITY=v08
LECTURE_DESIGN=v08
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:7b
```

The dependency specification contains bounded version ranges rather than a fully pinned, hash-locked environment. This improves flexibility but does **not guarantee identical future dependency builds**; a future hardening effort should create a reproducible lockfile or image digest.

### 10.3 Maintainability decisions

- **Separate modules** keep PDF parsing, inference, selection, sequencing and presentation formatting independently testable.
- **Typed API models** make invalid plans more difficult to propagate through export.
- **Deterministic checks** provide predictable behavior around slide counts and source representation.
- **Graceful ordering fallbacks** reduce dependence on perfect model compliance.
- **Provider-neutral tests** minimize duplicated verification logic across VM platforms.
- **Explicit evidence files** support inspection and regression review.

### 10.4 Operational cost and cleanup

The final evaluation used an existing AWS instance, a dedicated Jetstream2 VM, a Multipass VM and a Google Cloud Free Trial VM. Cloud costs depend on actual provider billing, resource uptime, storage and IP allocations. This report **does not claim a measured total monetary cost** because no complete billing export was collected as part of the four end-to-end results. Idle instances, disks and IP resources should be stopped or released where appropriate after the demonstration.

---

## 11. Reproducing the Verified Workflow

### 11.1 Local application startup

With the existing Python environment activated and a working Ollama server reachable:

```bash
cd ~/ale3665
source ~/.venvs/lecture-slide-generator/bin/activate

PYTHONPATH=src python -m pytest -q tests/

LECTURE_PLANNER=v07 \
LECTURE_QUALITY=v08 \
LECTURE_DESIGN=v08 \
PYTHONPATH=src \
uvicorn lecture_slide_generator.main:app \
  --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/lecture-workspace` on the machine where the port is accessible. This is a **local address**, not a public deployment URL.

### 11.2 Repeating the full smoke test

With the correct SSH forward established for a chosen environment:

```bash
python deploy/provider_smoke.py \
  --provider google-cloud \
  --url http://127.0.0.1:8003 \
  --full \
  --slides 12 \
  --audience advanced \
  --pdf /path/to/Lecture_01_AI_Foundations.pdf \
  --pdf /path/to/Lecture_02_Machine_Learning_Basics.pdf \
  --pdf /path/to/Lecture_03_Responsible_AI_Applications.pdf \
  --output /tmp/google-cloud-repeat.json
```

Provider labels accepted by the smoke runner are `multipass`, `jetstream2`, `aws`, and `google-cloud`. Local forwarded ports during the recorded tests were **8000, 8001, 8002, and 8003**, respectively. A rerun should use a **new output filename** instead of overwriting the historical committed evidence.

For provider-specific access and infrastructure procedures, see [`deploy/MULTICLOUD_RUNBOOK.md`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/MULTICLOUD_RUNBOOK.md). The Docker/Compose files in that directory are supporting deployment artifacts, **not evidence of four successful Docker-based deployments**.

### 11.3 Presentation structure audit

```bash
python tools/audit_pptx.py /path/to/lecture.pptx
```

This prints the deck's slide count and structural warnings. It is not a substitute for instructor review of factual correctness, slide readability or pedagogical sequencing.

---

## 12. Design Trade-offs and Limitations

| Design choice | Benefit | Limitation |
|---|---|---|
| Windows-hosted inference separated from VM hosting | Small VM footprints; model endpoint reused across providers | External service and tunnel dependency; no model failover |
| Exact quoted evidence validation | Rejects obviously untraceable excerpts | Does not establish semantic entailment |
| Source-balanced teaching-unit selection | Avoids silently omitting a supplied PDF | Coverage does not prove retention of each PDF's most important concepts |
| Deterministic duplicate and quality heuristics | Testable, predictable selection | May reject useful conceptual overlap or favor superficial lexical signals |
| Instructor-reviewed outline | Human editorial control before artifact generation | Requires an additional review step |
| Rule-guided instructional ordering | Reduces obviously misplaced concepts | Not a validated model of optimal pedagogy |
| Source-page-based enrichment | Does not invent facts at enrichment time | May miss good paraphrases or select weak nearby text |
| Deterministic python-pptx export | Editable, reliable structure and slide count | Less design flexibility than interactive professional authoring tools |
| Lightweight Python VM deployment | Proven functional portability on small instances | No production queue, load balancer, autoscaler or HA arrangement |
| Single common smoke request | Clear and reproducible functional check | Insufficient for broad performance or content-quality generalization |

Additional limitations include lack of OCR support for arbitrary scanned PDFs, no formal multi-tenant authentication system, absence of load or soak tests, no user study measuring learning outcomes, no verified statistically significant provider ranking, and no formal security audit.

---

## 13. Future Development and Research Directions

### 13.1 Rigorous educational-content evaluation

Create an instructor-annotated benchmark spanning multiple technical subjects and PDF formats. Evaluate concept-level precision and recall, unsupported-claim rate, topical redundancy, source coverage, progression quality, human editing time and usefulness to educators. Compare the source-grounded v0.8 workflow to a direct LLM-to-slides baseline, using an explicit scoring rubric.

### 13.2 Independent model hosting and service resilience

Move inference to an authorized GPU-capable research or managed endpoint when resources permit. Introduce authenticated model access, TLS, health checks, request queues, bounded concurrency and automated recovery. This would remove the dependence on a particular Windows host and temporary tunnels.

### 13.3 Controlled performance and cost benchmarking

Repeat the same workload many times per provider. Record CPU and memory utilization, storage I/O, model token usage, warm-up state, network latency, generated tokens, end-to-end response distribution and cloud billing. Use repeated trials and controlled conditions before drawing performance or economic conclusions.

### 13.4 Document understanding improvements

Add optional OCR for image-only PDFs, table and figure extraction, semantic entailment checks for source claims, finer page-span provenance and improved handling of mixed-format academic materials.

### 13.5 Production architecture

Introduce authenticated user sessions, a persistent job queue, bounded document retention, encrypted data storage, structured tracing, deployment automation, container-image locking, CI gates and observability dashboards. These are reasonable extensions, **not implemented production guarantees**.

---

## 14. Conclusion

The AI-Powered Lecture Slide Generator demonstrates an end-to-end, source-aware workflow for converting lecture PDFs into instructor-reviewable teaching outlines and editable PowerPoint presentations. The system combines a configurable open-weight model with deterministic evidence checks, concept filtering, instructional sequencing and structured rendering, giving educators more control than an opaque one-shot generation request.

The project's multicloud component was successfully validated across **Multipass, Jetstream2, AWS EC2, and Google Compute Engine**. In each environment, the application processed the same three-PDF input, generated a **12-slide** plan representing **all three sources**, and exported a structurally recognizable 12-slide PowerPoint. The regression suite reported **46 passing tests**. These results establish **functional application portability** with centrally hosted Qwen inference; they do not establish independent cloud model deployment, universal factual correctness or a cloud-performance ranking.

Taken together, the implementation and evidence provide a concrete demonstration of **AI engineering, cloud computing, secure distributed architecture, automated testing, and DevOps discipline** within a single technically grounded course project.

---

## Appendix A. Detailed Verification Results

The tables below contain the supporting measurements for the findings described in Section 9. They are based on one recorded full run per provider and should not be treated as controlled latency comparisons.

### A.1 Per-provider end-to-end verification

The values below are transcribed from the committed provider reports, collected on **December 10, 2026 UTC** (the evening of December 9 in Chicago).

| Provider | Health | Workspace | Outline HTTP | Outline time (s) | Export HTTP | Export time (s) | Slides | Sources | PPTX bytes | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Multipass** | 200 | 200 | 200 | **53.523** | 200 | **0.077** | 12 | 3 | 48,290 | **PASS** |
| **Jetstream2** | 200 | 200 | 200 | **50.372** | 200 | **0.208** | 12 | 3 | 48,195 | **PASS** |
| **AWS EC2** | 200 | 200 | 200 | **56.755** | 200 | **0.244** | 12 | 3 | 48,296 | **PASS** |
| **Google Cloud** | 200 | 200 | 200 | **52.666** | 200 | **0.520** | 12 | 3 | 48,290 | **PASS** |

**Primary evidence:**

- [`reports/multipass_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/multipass_full.json)
- [`reports/jetstream2_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/jetstream2_full.json)
- [`reports/aws_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/aws_full.json)
- [`reports/google-cloud_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/google-cloud_full.json)

### A.2 Aggregate verification summary

| Metric | Recorded value |
|---|---:|
| Successful full provider tests | **4/4** |
| Slides exported per test | **12** |
| PDF sources represented per test | **3** |
| Mean observed outline duration | **53.329 s** |
| Shortest observed outline duration | **50.372 s** |
| Longest observed outline duration | **56.755 s** |
| Outline-duration range | **6.383 s** |
| Observed export duration range | **0.077–0.520 s** |
| Local regression test result | **46 passed** |

The relatively short export stage is consistent with a deterministic rendering operation after the longer inference-and-planning stage. However, the times are **single observed runs**, not latency distributions or benchmark repetitions.

---

## Appendix B. Deliverables and Evidence Index

| Artifact | Repository path | Purpose |
|---|---|---|
| **Final project report** | `project/project.md` | This document |
| Original project proposal/midterm | [`project/midterm.md`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/midterm.md) | Original goals, designs and proposed evaluation |
| Project overview | [`project/README.md`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/README.md) | Navigation and quick overview |
| Supplementary technical report | [`project/final_implementation_report.md`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/final_implementation_report.md) | Concise final technical summary |
| Application source | [`src/lecture_slide_generator/`](https://github.com/cloudmesh-ai-luc/ale3665/tree/main/src/lecture_slide_generator) | FastAPI, inference, planning, and PowerPoint rendering |
| Automated tests | [`tests/`](https://github.com/cloudmesh-ai-luc/ale3665/tree/main/tests) | Regression and contract tests |
| Common runtime requirements | [`deploy/requirements.runtime.txt`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/requirements.runtime.txt) | Application dependencies |
| Deployment runbook | [`deploy/MULTICLOUD_RUNBOOK.md`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/MULTICLOUD_RUNBOOK.md) | Provider access and smoke-test procedures |
| Provider summary | [`deploy/PROVIDER_STATUS.md`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/PROVIDER_STATUS.md) | Aggregated outcomes |
| Multipass evidence | [`reports/multipass_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/multipass_full.json) | End-to-end result |
| Jetstream2 evidence | [`reports/jetstream2_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/jetstream2_full.json) | End-to-end result |
| AWS evidence | [`reports/aws_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/aws_full.json) | End-to-end result |
| Google Cloud evidence | [`reports/google-cloud_full.json`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/reports/google-cloud_full.json) | End-to-end result |
| PowerPoint audit | [`tools/audit_pptx.py`](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/tools/audit_pptx.py) | Structural presentation inspection |

### Technical references

1. FastAPI. *Official Documentation.* https://fastapi.tiangolo.com/
2. Pydantic. *Official Documentation.* https://docs.pydantic.dev/
3. PyMuPDF. *Official Documentation.* https://pymupdf.readthedocs.io/
4. python-pptx. *Official Documentation.* https://python-pptx.readthedocs.io/
5. Ollama. *Official Documentation.* https://docs.ollama.com/
6. Qwen Team. *Qwen2.5 Model Information.* https://qwenlm.github.io/blog/qwen2.5/
7. Canonical. *Multipass Documentation.* https://documentation.ubuntu.com/multipass/
8. Jetstream2. *User Documentation.* https://docs.jetstream-cloud.org/
9. OpenStack. *Documentation.* https://docs.openstack.org/
10. Amazon Web Services. *Amazon EC2 Documentation.* https://docs.aws.amazon.com/ec2/
11. Google Cloud. *Compute Engine Documentation.* https://cloud.google.com/compute/docs
12. pytest. *Documentation.* https://docs.pytest.org/
13. Cloudmesh AI. *Cloudmesh AI VM Source Repository.* https://github.com/cloudmesh-ai/cloudmesh-ai-vm

---

## Appendix C. Course-Lecture Demo and Mixed-Format Extension

The repository includes a [reproducible course-lecture demonstration](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/demo/README.md) using Professor Gregor von Laszewski's original [Introduction to Cloud Computing Markdown lecture](https://github.com/cloudmesh-ai/cloudmesh-ai-lecture/blob/main/docs/section/cloud/fundamentals/introduction.md). The example explains how to upload the original lecture, generate an instructor-reviewable outline, and export a PowerPoint with section-level attribution. The demo is also linked from the [published Demo page](https://cloudmesh-ai-luc.github.io/ale3665/demo/).

A subsequent input-handling extension accepts text-based PDFs and UTF-8 Markdown (`.md`, `.markdown`) in the same staged upload, with an upper bound of **50 MiB per file and 100 MiB combined**. These are byte-size caps, not promises about maximum pages, extracted characters, Qwen inference workload, or cloud-memory capacity. Existing source IDs and the outline/export data contract are preserved; for Markdown, numeric locations refer to sequential text **sections**, not physical pages.

**Verification boundary:** The four-cloud measurements, 46 earlier passing tests, and all quantitative results elsewhere in this report describe the original three-PDF workflow. The new Markdown and larger-upload enhancement requires its own regression checks and live Ollama test before its functionality can be claimed as independently validated on all four providers.

---

*This document is the final technical account of the implemented and tested project. Numerical deployment claims are supported by committed JSON evidence. Unverified proposal goals and prospective enhancements are explicitly identified as limitations or future work.*
