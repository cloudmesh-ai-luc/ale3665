# Final 10-Minute Technical Walkthrough

**Format:** Live application walkthrough; no presentation slides required.  
**Focus:** Technical implementation, architecture, Cloud Computing, DevOps, and AI.

## Demonstration setup

Use the **working local WSL application** for the live walkthrough to reduce dependence on public-cloud connectivity. Have three text-based sample lecture PDFs ready. Keep Ollama/Qwen2.5:7B running, and choose **Advanced** and **12 slides**. Bring up this repository and the JSON provider reports in separate browser or terminal tabs. A previously generated PPTX is a practical fallback if inference or networking fails during the presentation.

In one WSL terminal:

```bash
cd ~/ale3665
source ~/.venvs/lecture-slide-generator/bin/activate
PYTHONPATH=src python -m pytest -q tests/
```

For the app (in another terminal):

```bash
cd ~/ale3665
source ~/.venvs/lecture-slide-generator/bin/activate
LECTURE_PLANNER=v07 LECTURE_QUALITY=v08 LECTURE_DESIGN=v08 \
PYTHONPATH=src uvicorn lecture_slide_generator.main:app \
  --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/lecture-workspace` and verify `/health`. Have a finished sample PPTX on hand. If generation takes around 50–60 seconds, use that time to explain the architecture; do not misrepresent the timing as a guaranteed benchmark.

## 0:00–1:00 — Problem and solution

**Say:** "Educators often need to turn existing material into coherent lecture slides. My project uses a FastAPI application and an open-weight language model to process lecture PDFs, propose a grounded outline, let the educator review it, and export PowerPoint. I also tested the same application on four different virtual-machine platforms."

**Show:** Browser workspace, input controls, project README.

## 1:00–3:30 — Live application demonstration

**Do:** Upload the three lecture PDFs, choose Advanced, enter a title, request 12 slides, and generate an outline. Inspect the selected topics and source associations. Review and export the deck; open the PowerPoint if time permits.

**Say:** "The PDF text is extracted and organized into candidate teaching units. Qwen helps with concept generation, while selection and sequencing safeguards reduce duplication and implausible orderings. The educator can review the outline before exporting the PowerPoint. The test requests a precise slide count and requires all sources to be represented."

**If inference is slow:** Use the waiting time to explain source extraction and the pipeline; switch to the pre-generated example if the live call stalls.

## 3:30–6:00 — Architecture and code

**Show these modules as needed:**

- `src/lecture_slide_generator/main.py` and `lecture_routes.py` — FastAPI and the generation endpoints.
- `lecture_workflow.py` and `teaching_unit_extractor.py` — PDF intake and model-driven teaching unit extraction.
- `lecture_v07_adapter.py`, `planner_v07.py`, `quality_selector_v08.py`, `sequencing_v08.py`, `depth_v08.py` — selection, structure, and teaching order.
- `llm.py` — configured Ollama model endpoint.
- `generator.py` and `presentation_v08.py` — deterministic PowerPoint export.

**Say:** "I intentionally separate model inference from web application hosting. The small VMs run FastAPI and PDF/PPTX processing. Ollama hosts Qwen2.5:7B on Windows; authenticated SSH tunnels let remote VMs reach it while their APIs remain bound to localhost. This proves application portability, not independent cloud model hosting."

## 6:00–8:00 — Cloud Computing and DevOps evidence

**Show:** `project/final_implementation_report.md`, `deploy/PROVIDER_STATUS.md`, and the four reports under `reports/`.

**Say:** "I deployed the same application on Multipass, Jetstream2 OpenStack, AWS EC2, and Google Compute Engine. Each processed the same three PDFs and produced a 12-slide PowerPoint. Every provider report recorded a successful health check, workspace response, outline and export. The code and runtime requirements were reused, while networking and VM provisioning differed by provider."

**Show terminal:**

```bash
PYTHONPATH=src python -m pytest -q tests/
python3 -m json.tool reports/google-cloud_full.json
```

Note the verified **46 passing tests** and the limitations of single-run timings.

## 8:00–9:15 — Decisions and trade-offs

**Say:** "The main trade-off is keeping inference on an existing Windows host rather than running a large model on every VM. This reduces cloud RAM requirements and makes four-provider testing feasible, but requires an SSH tunnel and a reachable model host. I also preserve educator review because source matching and structural tests cannot fully certify educational accuracy."

Mention the differences between a local VM, an OpenStack research cloud, and two public clouds. Avoid claiming a provider is 'fastest' based on one run.

## 9:15–10:00 — Close and invite questions

**Say:** "The key result is a working PDF-to-PowerPoint AI pipeline verified end-to-end in four environments. The code, regression suite, deployment runbook, and provider-specific JSON reports are in the repository. Next steps could include automatic content-quality scoring, containerized deployment, independently cloud-hosted inference, and broader evaluation."

## Anticipated professor questions

**Why Qwen instead of a commercial API?** To demonstrate an open-weight inference workflow without a proprietary paid generation API. It also makes model serving configurable and inspectable.

**Is Qwen running on AWS or GCP?** No. The application runs there; Qwen is hosted on Windows Ollama and accessed through SSH. Be explicit about that separation.

**What makes the slides grounded?** Candidate teaching units are tied to extracted PDF evidence; the pipeline filters, selects, and organizes them. Human review is still necessary because text evidence alone does not prove pedagogical or factual correctness.

**Why did you choose small VMs?** The model isn't loaded into each VM, so lightweight instances were sufficient for the demonstrated API, document-processing, and export pipeline; the four smoke tests verified this for the selected inputs.

**Are the timing numbers a provider performance ranking?** No. They are one-shot functional observations, heavily affected by the shared model host and networking.

**How did you apply DevOps?** Version-controlled code, test suite, common runtime requirements, repeatable VM deployment procedures, health checks, JSON smoke reports, and separate provider-specific validation.

**How do you prevent the API or Ollama from being publicly exposed?** Bind services to `127.0.0.1`, use SSH forwarding and restricted SSH ingress, and keep credentials and private keys outside the repository.

## Demonstration fallback

If one cloud VM is stopped, the four existing reports remain valid historical evidence. Do not relabel a WSL localhost test as a cloud VM test. If local inference fails live, demonstrate the already-generated PPTX, run the offline tests, and explain the full smoke-test results honestly. No need to run four simultaneous cloud tunnels during the presentation.
