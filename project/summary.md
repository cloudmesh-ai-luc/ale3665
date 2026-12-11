# Project Overview
The **AI‑Powered Lecture Slide Generator** transforms one or more text‑based PDFs into a structured lecture outline and an editable PowerPoint deck.  The workflow extracts page‑level text (PyMuPDF), requests teaching‑unit candidates from the open‑weight Qwen2.5 7B model via Ollama, validates exact source evidence, applies deterministic filtering, sequencing and enrichment, and finally renders the approved outline with python‑pptx.  The system is hosted as a FastAPI web service, offering a browser workspace and a REST API.  Its primary business value is to automate the repetitive parts of slide preparation while preserving source traceability and instructor control, thereby saving educators time and reducing the risk of unsupported statements.

# Cloud Computing
Four infrastructure targets are used: **Multipass** (local Ubuntu 24.04 VM), **Jetstream2** (OpenStack), **AWS EC2** (t3.micro, us‑east‑2) and **Google Compute Engine** (e2‑micro, us‑central1‑a).  Across all providers the application runs on a small Ubuntu VM (≈1–2 vCPU, 1–2 GiB RAM) and connects to a Windows‑hosted Ollama inference service over an **SSH‑tunnel**, keeping both the FastAPI port (8000) and Ollama port (11434) bound to 127.0.0.1.  This design provides scalability (the same container image can be launched on any VM), cost optimisation (free‑tier or minimal‑size instances), secure networking (firewall rules, private ports), and lightweight storage (PDF size limit 10 MiB, 15 GB disk).

# DevOps
Development is tracked in **GitHub** with explicit commit history and evidence reports.  Automated quality is ensured by **pytest** (46 passing tests) and a provider‑neutral **smoke‑test runner** (`deploy/provider_smoke.py`) that validates health, outline generation, source coverage and PPTX export for each cloud target.  Deployment artefacts include a **Dockerfile**, a **Docker‑Compose** definition (`deploy/compose.cloud.yml`), and a **systemd** service with a health‑check.  Configuration is managed via environment variables (e.g., `LECTURE_PLANNER=v07`, `OLLAMA_URL`), and reproducibility is documented in `deploy/MULTICLOUD_RUNBOOK.md`.

# AI
The pipeline leverages the **Qwen2.5 7B** model served by **Ollama**.  PDFs are chunked into 3 800‑character sections with 250 character overlap, and the model returns JSON teaching units plus a quoted evidence snippet.  Deterministic post‑processing (deduplication, Jaccard similarity, source‑balance, stage‑aware sequencing) guarantees the requested slide count and representation of every input document.  Functional verification shows successful generation of a **12‑slide** deck from three PDFs on all four providers, with slide‑export times < 1 s.

# Cross‑Domain Integration
CI builds a container that bundles the FastAPI app and an Ollama service; the same image is deployed on each VM.  The **provider‑neutral smoke runner** automates end‑to‑end tests across cloud VMs, linking the DevOps pipeline to the cloud provisioning steps and the AI inference endpoint via SSH tunnelling.  Environment variables unify configuration, enabling a single codebase to operate in disparate cloud environments while still invoking the external LLM.

# Keywords
AI‑Powered Lecture Slide Generator, FastAPI, Qwen2.5, Ollama, Multicloud, DevOps, PDF‑to‑PowerPoint, Source Grounding

# References
- **Repository URL** – [https://github.com/cloudmesh-ai-luc/ale3665](https://github.com/cloudmesh-ai-luc/ale3665)
- **Report URL** – [https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/final_implementation_report.md](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/final_implementation_report.md)
- **Documentation/Manual URL** – [https://github.com/cloudmesh-ai-luc/ale3665/blob/main/README.md](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/README.md)