# AI-Powered Lecture Slide Generator — Final Project

**Course:** Cloud Computing, DevOps, and AI  
**Instructor:** Professor Gregor von Laszewski  
**Repository:** [`cloudmesh-ai-luc/ale3665`](https://github.com/cloudmesh-ai-luc/ale3665)  
**Implementation branch:** `feature/lecture-quality-v08`

## Project documents

| Document | Purpose |
|---|---|
| [Original project proposal](project.md) | Original scope, objectives, and planned evaluation. Preserved unchanged. |
| [Final implementation and evaluation report](final_implementation_report.md) | Delivered architecture, verified features, security model, limitations, and four-provider results. |
| [10-minute technical walkthrough](demo_walkthrough.md) | Live-demo script, architecture/code review, contingency plan, and anticipated questions. |

## Delivered application

The application accepts text-based lecture PDFs, extracts candidate teaching units, builds an instructor-reviewable outline, and exports a PowerPoint presentation. The tested configuration uses Qwen2.5:7B via Ollama, FastAPI, PyMuPDF, and `python-pptx`. It provides a browser workspace and REST API, with a Version 0.8 quality pipeline and configurable slide count and audience selection.

The same application was deployed and passed the **three-PDF, 12-slide, Advanced-audience** functional smoke test in **Multipass, Jetstream2, AWS EC2, and Google Compute Engine**. In all four tests, the model inference service remained hosted on Windows and was accessed through authenticated SSH tunnels. **This is application portability, not independently hosted cloud LLM inference.**

## Implementation and evidence

| Artifact | Location |
|---|---|
| Application code | [`../src/lecture_slide_generator/`](../src/lecture_slide_generator/) |
| Automated tests | [`../tests/`](../tests/) |
| Deployment guide | [`../deploy/MULTICLOUD_RUNBOOK.md`](../deploy/MULTICLOUD_RUNBOOK.md) |
| Provider verification status | [`../deploy/PROVIDER_STATUS.md`](../deploy/PROVIDER_STATUS.md) |
| Multipass end-to-end report | [`../reports/multipass_full.json`](../reports/multipass_full.json) |
| Jetstream2 end-to-end report | [`../reports/jetstream2_full.json`](../reports/jetstream2_full.json) |
| AWS end-to-end report | [`../reports/aws_full.json`](../reports/aws_full.json) |
| Google Cloud end-to-end report | [`../reports/google-cloud_full.json`](../reports/google-cloud_full.json) |

The existing course assignments and infrastructure contributions remain in their original directories. See the [repository README](../README.md) for the broader semester record.
