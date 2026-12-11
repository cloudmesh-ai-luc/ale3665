# AI‑Powered Lecture Slide Generator
**Author:** Alessandra Vellucci Solari
**Supervisor:** Gregor von Laszewski
**Keywords:** AI, FastAPI, Qwen2.5, Ollama, Multicloud, DevOps, PDF‑to‑PowerPoint, Source Grounding

## Project Overview
The AI‑Powered Lecture Slide Generator converts one or more text‑based PDFs into a structured lecture outline and an editable PowerPoint deck. It extracts page‑level text with PyMuPDF, queries an open‑weight Qwen2.5 7B model via Ollama for teaching‑unit candidates, validates exact source evidence, applies deterministic filtering, sequencing and enrichment, and finally renders the approved outline with python‑pptx. The system automates repetitive slide‑preparation work while preserving source traceability and giving instructors full editorial control.

## Cloud Computing
The application is deployed on four target environments: **Multipass** (local Ubuntu 24.04 VM), **Jetstream2** (OpenStack), **AWS EC2** (t3.micro, us‑east‑2) and **Google Compute Engine** (e2‑micro, us‑central1‑a). Each VM runs a lightweight Ubuntu instance (≈1–2 vCPU, 1–2 GiB RAM) with a 15 GB disk and a 10 MiB PDF‑size limit. A Windows‑hosted Ollama inference service is accessed through an SSH tunnel, keeping both FastAPI (8000) and Ollama (11434) ports bound to 127.0.0.1. This design provides scalability, cost optimisation (free‑tier or minimal‑size instances), secure networking (firewall rules, private ports) and modest storage requirements.

## DevOps
Development is tracked in GitHub with explicit commit history and evidence reports. Automated quality is ensured by **pytest** (46 passing tests) and a provider‑neutral smoke‑test runner (`deploy/provider_smoke.py`) that validates health, outline generation, source coverage and PPTX export for each cloud target. Deployment artefacts include a **Dockerfile**, a **Docker‑Compose** definition, and a **systemd** service with a health‑check. Configuration is managed through environment variables (e.g., `LECTURE_PLANNER=v07`, `OLLAMA_URL`), and reproducibility is documented in `deploy/MULTICLOUD_RUNBOOK.md`.

## AI
The pipeline leverages the **Qwen2.5 7B** model served by **Ollama**. PDFs are chunked into three 800‑character sections with 250‑character overlap; the model returns JSON teaching units plus a quoted evidence snippet. Deterministic post‑processing (deduplication, Jaccard similarity, source‑balance, stage‑aware sequencing) guarantees the requested slide count and representation of every input document. Functional verification shows successful generation of a **12‑slide** deck from three PDFs on all four providers, with slide‑export times < 1 s.

## Cross‑Domain Integration
CI builds a container that bundles the FastAPI app and an Ollama service; the same image is deployed on each VM. The provider‑neutral smoke runner automates end‑to‑end tests across cloud VMs, linking the DevOps pipeline to cloud provisioning steps and the AI inference endpoint via SSH tunnelling. Environment variables unify configuration, enabling a single codebase to operate in disparate cloud environments while still invoking the external LLM.

## References
- Repository URL: [https://github.com/cloudmesh-ai-luc/ale3665](https://github.com/cloudmesh-ai-luc/ale3665)  
- Report URL: [https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/final_implementation_report.md](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/final_implementation_report.md)  
- Documentation/Manual URL: [https://github.com/cloudmesh-ai-luc/ale3665/blob/main/README.md](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/README.md)