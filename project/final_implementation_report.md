# Final Implementation and Evaluation Report

## AI-Powered Lecture Slide Generator

**Course:** Cloud Computing, DevOps, and AI  
**Instructor:** Professor Gregor von Laszewski  
**Status:** Four deployment environments passed the documented functional test  
**Evidence date:** December 10, 2026 (UTC; December 9 in Chicago)

## 1. Executive summary

This individual project implements a web-based AI lecture-slide generator. It transforms uploaded text-based lecture PDFs into structured teaching concepts, allows the educator to review a proposed lecture outline, and exports a PowerPoint deck. Its central design choice is to separate **application hosting** from **LLM inference** so that the application can run on resource-constrained virtual machines while the Qwen2.5:7B model runs on a separate Windows host.

The application was verified in four environments: **Multipass, Jetstream2 (OpenStack), AWS EC2, and Google Compute Engine**. Each passed the same functional test: three lecture PDF inputs, an Advanced audience setting, a requested 12-slide outline, and a successful 12-slide PowerPoint export. The four reports are committed in `reports/` and the deployment procedures are in `deploy/`.

These tests demonstrate **functional cross-environment portability**. They do not independently validate all educational claims in the output, establish high availability, or measure the performance of an LLM running natively on each provider.

## 2. Problem and objectives

Preparing lecture slides from existing source materials requires both content organization and careful decisions about teaching order. Generic language-model generation can repeat ideas, mix concepts, or introduce unsupported explanations. This application addresses those concerns through document-grounded extraction, concept selection, instructor review, and deterministic export.

The implementation objectives were to support multi-PDF ingestion, preserve requested slide counts, provide instructor-reviewable content, use an open-weight LLM, export PowerPoint, and demonstrate a reproducible deployment/testing workflow across four required infrastructures.

The original goals and planned metrics remain documented in [project.md](project.md). Not every proposed metric was measured; see Section 7.

## 3. Implemented technical architecture

```text
Educator / browser workspace
       |
       v
FastAPI application (runs on each VM)
       |
       +--> PDF intake and PyMuPDF text extraction
       |         |
       |         v
       |    Teaching-unit extraction and source evidence
       |         |
       |         v
       |    v0.8 concept selection, sequencing, and content-depth rules
       |         |
       |         v
       |    Instructor-reviewable outline
       |         |
       |         v
       |    python-pptx renderer and .pptx export
       |
       +--> HTTP health and workspace endpoints

LLM calls from application ---- authenticated SSH tunnel ----> Ollama / Qwen2.5:7B
                                                        Windows inference host
```

### Core technologies

| Layer | Implementation | Responsibility |
|---|---|---|
| User interface | Browser workspace (HTML/CSS/JavaScript) | Upload PDFs, select lecture settings, inspect outline, download PowerPoint |
| Web API | FastAPI / Uvicorn | Request validation, generation endpoints, download response |
| Source processing | PyMuPDF | Extract text from supported PDF pages |
| LLM | Qwen2.5:7B through Ollama | Propose teaching units and lecture order |
| Teaching pipeline | `planner_v07.py`, `lecture_v07_adapter.py`, v0.8 quality modules | Validate, select, sequence, and organize teaching concepts |
| Export | `generator.py`, `presentation_v08.py`, `python-pptx` | Build a 12-slide presentation from the approved outline |
| Deployment | Ubuntu VM, systemd or foreground Uvicorn, SSH | Run application on each provider with restricted service exposure |
| Validation | pytest, `deploy/provider_smoke.py`, `tools/audit_pptx.py` | Regression, HTTP, outline, export, and PPTX structural checks |

The main verified API routes include `/health`, `/lecture-workspace`, `/api/lecture/outline`, and `/api/lecture/export`. The generated outline can be reviewed before export. Each environment uses the same committed application; cloud-specific differences are primarily VM provisioning, authentication, and networking.

### Why this architecture

**Separation of inference and application hosting.** AWS `t3.micro` and Google `e2-micro` have roughly 1 GiB of RAM; they are suitable for a lightweight FastAPI process but not for running Qwen2.5:7B locally. A Windows Ollama service provides the model for the tested deployment. SSH reverse tunnels keep the model API available to each VM without creating a public Ollama endpoint.

**Document-grounded workflow.** The PDF extractor provides the evidence text used by teaching-unit extraction and validation. The system performs filtering, duplicate reduction, and ordering, but machine checks cannot guarantee complete educational correctness. Instructor review remains an important step.

**Deterministic presentation export.** Slide titles and selected points are preserved through a PowerPoint renderer, with multiple layouts in Version 0.8. This makes export behavior more predictable than asking a model to write PPTX internals.

## 4. Deployment environments

| Provider | Application host | Approximate VM configuration | Inference location |
|---|---|---|---|
| Multipass | Ubuntu 24.04 local VM | 2 vCPUs, 2 GB RAM, 15 GB disk | Windows Ollama over SSH tunnel |
| Jetstream2 | OpenStack `m3.small` Ubuntu 24.04 VM | 2 vCPUs, 6 GB RAM, 20 GB disk | Windows Ollama over SSH tunnel |
| AWS EC2 | Existing Ubuntu 24.04 `t3.micro` | 2 vCPUs, 1 GiB RAM | Windows Ollama over SSH tunnel |
| Google Compute Engine | Ubuntu 24.04 `e2-micro`, `us-central1-a` | Shared-core VM, approximately 1 GiB RAM, 15 GB disk | Windows Ollama over SSH tunnel |

The FastAPI service was bound to `127.0.0.1:8000` on each remote VM and accessed through SSH forwarding. Qwen was reached through an authenticated reverse tunnel to Ollama on Windows. The deployment **does not imply that Qwen was installed on Jetstream2, AWS, or Google Cloud**.

## 5. End-to-end validation results

All four functional tests used **three text-based PDF lectures**, audience **Advanced**, and requested **12 slides**. The smoke runner verified successful HTTP responses, 12 output slides, and representation of all three input sources. Recorded results:

| Provider | Health / workspace | Outline time | Export time | PPTX size | Result |
|---|---|---:|---:|---:|---|
| Multipass | HTTP 200 / HTTP 200 | 53.523 s | 0.077 s | 48,290 bytes | PASS |
| Jetstream2 | HTTP 200 / HTTP 200 | 50.372 s | 0.208 s | 48,195 bytes | PASS |
| AWS EC2 | HTTP 200 / HTTP 200 | 56.755 s | 0.244 s | 48,296 bytes | PASS |
| Google Cloud | HTTP 200 / HTTP 200 | 52.666 s | 0.520 s | 48,290 bytes | PASS |

Evidence files:

- [`reports/multipass_full.json`](../reports/multipass_full.json)
- [`reports/jetstream2_full.json`](../reports/jetstream2_full.json)
- [`reports/aws_full.json`](../reports/aws_full.json)
- [`reports/google-cloud_full.json`](../reports/google-cloud_full.json)

The local regression suite returned **46 passing tests**. A separate locally generated 12-slide PPTX passed a structural audit with **zero structural warnings**. The audit confirms structural properties rather than factual accuracy or teaching quality.

**Interpretation:** These times reflect one observed functional run per provider. The common Windows-hosted inference server, network variability, model warm-up, and differences in VM resources mean they are **not controlled performance benchmarks**. Small timing differences must not be interpreted as provider rankings.

## 6. Security, DevOps, and reproducibility

- Secrets and SSH private keys remain outside the repository. OpenStack application credentials, AWS credentials, Google authorization material, and tunnel keys must not be committed.
- FastAPI and Ollama ports are bound to loopback addresses; the remote application is reached over SSH rather than by exposing port 8000 to the internet.
- Security groups/firewall rules restrict inbound SSH. Existing shared Jetstream2 machines were not repurposed for the lecture-generator deployment.
- Git branches and explicit commits preserve implementation and test evidence. Provider reports record actual API results rather than asserting success solely from VM provisioning.
- The common runtime dependency list is `deploy/requirements.runtime.txt`; installation and smoke-test instructions appear in [`deploy/MULTICLOUD_RUNBOOK.md`](../deploy/MULTICLOUD_RUNBOOK.md).
- Re-run application regression tests from the repository root with `PYTHONPATH=src python -m pytest -q tests/`.
- Run `python tools/audit_pptx.py /path/to/deck.pptx` to inspect exported PPTX structure.

## 7. Trade-offs and limitations

1. **External inference dependency.** A deployed VM needs access to the Windows Ollama host and an active SSH tunnel. This architecture is appropriate for the course demonstration but is not a self-contained, always-on cloud LLM deployment.
2. **PDF scope.** The demonstrated extraction workflow targets text-based PDFs; arbitrary scanned PDFs are not automatically covered.
3. **Grounding limits.** The pipeline checks source evidence and content structure, but evidence matching does not constitute a full independent factual or pedagogical evaluation. Educator review remains required.
4. **Resource and performance limits.** AWS and GCP tests used small instances and a shared external model. No load test, reliability SLO, autoscaling benchmark, or controlled cloud performance comparison was demonstrated.
5. **Proposal versus results.** The original proposal named broader goals, such as testing at least five PDFs in one request, ten representative topics, or quantifying essential-concept coverage. The documented four-provider smoke tests used three PDFs and do **not** establish achievement of those broader targets.
6. **Network and billing lifecycle.** Tunnel sessions terminate when closed; cloud VMs, disks, and IP resources may continue using allocation quota or trial credits until explicitly managed.

## 8. Reproducing the core checks

With the application installed and a reachable Ollama endpoint:

```bash
cd ~/ale3665
source ~/.venvs/lecture-slide-generator/bin/activate
PYTHONPATH=src python -m pytest -q tests/

LECTURE_PLANNER=v07 LECTURE_QUALITY=v08 LECTURE_DESIGN=v08 \
PYTHONPATH=src uvicorn lecture_slide_generator.main:app \
  --host 127.0.0.1 --port 8000
```

Then open `http://127.0.0.1:8000/lecture-workspace`, upload the three sample lecture PDFs, choose the Advanced audience and 12 slides, inspect the outline, and export PowerPoint. See [`deploy/MULTICLOUD_RUNBOOK.md`](../deploy/MULTICLOUD_RUNBOOK.md) for provider-specific installation and smoke-test commands.

## 9. Conclusion

The final implementation demonstrates a portable AI-enabled lecture-generation application operating on four different VM infrastructure environments. Its repeatable API contract, common testing approach, instructor-reviewable document-grounded pipeline, and separate LLM inference layer combine Cloud Computing, AI, and DevOps in one tested project. The verification evidence supports a **four-provider end-to-end functional success claim**, with educational-quality and controlled-performance limitations explicitly acknowledged.
