<!-- Final project homepage for the professor's MkDocs configuration. -->
# AI-Powered Lecture Slide Generator

**Source-grounded educational presentations using open-weight AI and multicloud infrastructure**

**Course:** Cloud Computing, AI & DevOps  
**Instructor:** Professor Gregor von Laszewski  
**Student:** Alessandra Vellucci Solari

## Project overview

This individual project develops a browser-accessible application that converts text-based educational PDFs and Markdown files into an instructor-reviewable lecture outline and exports an editable PowerPoint presentation. The implementation combines **FastAPI**, **PyMuPDF**, **Qwen2.5:7B through Ollama**, deterministic instructional-quality controls, and **python-pptx**.

The pipeline emphasizes traceability to uploaded documents, coverage of all sources, duplicate reduction, valid slide counts, meaningful instructional ordering, and educator review before export.

[**Read the complete final technical report**](project/project.md)

## Verified results

The same application was verified end-to-end on four infrastructure platforms. Every recorded test used **three PDFs**, an **Advanced** audience setting, and a **12-slide PowerPoint**. All three sources were represented in every outline.

| Application host | Outline generation | PPTX export | Result |
|---|---:|---:|---|
| Multipass | 53.523 s | 0.077 s | PASS |
| Jetstream2 | 50.372 s | 0.208 s | PASS |
| AWS EC2 | 56.755 s | 0.244 s | PASS |
| Google Compute Engine | 52.666 s | 0.520 s | PASS |

**Automated regression suite:** 46 tests passed during final local validation.

The cloud VMs hosted the **application**, while Qwen inference ran on a separate **Windows Ollama host** reached through SSH tunnels. The durations above are individual end-to-end observations, **not controlled benchmarks or provider performance rankings**.

## System architecture

```text
Educator / Web browser
       |
       v
FastAPI application (Multipass / Jetstream2 / AWS / Google Cloud)
       |
       +--> PDF extraction (PyMuPDF) / Markdown text sections
       +--> Source-grounded teaching-unit generation
       |         |
       |         +--> Qwen2.5:7B via SSH tunnel to Windows Ollama
       |         v
       +--> Quality selection and instructional sequencing (v0.8)
       +--> Instructor-reviewable outline
       +--> Deterministic PowerPoint export (python-pptx)
       v
Editable .pptx with source references
```

## Documentation and implementation

- [**Final project: architecture, methods, evaluation and limitations**](project/project.md)
- [**Demo: Professor's Cloud Computing lecture**](demo.md)
- [Source code](https://github.com/cloudmesh-ai-luc/ale3665/tree/main/src/lecture_slide_generator)
- [Automated test suite](https://github.com/cloudmesh-ai-luc/ale3665/tree/main/tests)
- [Deployment and verification runbook](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/MULTICLOUD_RUNBOOK.md)
- [Four-provider verification results](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/deploy/PROVIDER_STATUS.md)
- [Original midterm proposal](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/midterm.md)
- [Complete course repository](https://github.com/cloudmesh-ai-luc/ale3665)

**Scope:** The documented tests demonstrate application portability and a successful PDF-to-PPTX workflow. Independent assessment of educational accuracy, large-scale workloads, controlled cloud-performance comparisons, and production high availability remain future work.
