# Multicloud Provider Verification

## Verified Multicloud Deployment

The AI-Powered Lecture Slide Generator was successfully deployed
and tested across four infrastructure environments.

The same committed FastAPI application was used in each environment.
The pipeline processes PDF lecture materials, extracts grounded
teaching concepts, generates an instructor-reviewable outline,
and exports a PowerPoint presentation.

All end-to-end tests used:
- Three PDF documents
- Advanced audience level
- Twelve presentation slides
- Qwen2.5:7B via Ollama
- Automated HTTP, outline, and PowerPoint export checks

### Results

| Provider | Result | Outline Time | Export Time | PPTX Size |
|---|---|---:|---:|---:|
| Multipass | PASS | 53.523s | 0.077s | 48,290 |
| Jetstream2 | PASS | 50.372s | 0.208s | 48,195 |
| AWS EC2 | PASS | 56.755s | 0.244s | 48,296 |
| Google Cloud | PASS | 52.666s | 0.520s | 48,290 |

### Architecture

- Application runtime: FastAPI, Python, PyMuPDF, python-pptx.
- AI model: Qwen2.5:7B using Ollama on a Windows host.
- Inference connectivity: encrypted SSH reverse tunnels.
- Local VM platform: Multipass.
- Research cloud: Jetstream2 with OpenStack.
- Public cloud platforms: AWS EC2 and Google Compute Engine.
- Automated verification: pytest and provider_smoke.py.

The VM instances host the application, while inference runs
on the Windows Ollama host. Model inference was not independently
deployed on all cloud providers.

The recorded timings establish successful functional execution,
not comparative cloud performance under controlled conditions.

### Evidence

- reports/multipass_full.json
- reports/jetstream2_full.json
- reports/aws_full.json
- reports/google-cloud_full.json

### Security and Resource Management

FastAPI and Ollama API ports were bound to loopback interfaces.
SSH tunnels provided access without exposing those services
directly to the public internet.

Cloud credentials, SSH private keys, and secrets are not included
in the repository.

Cloud VMs and associated IP or disk resources should be monitored
and stopped or released when no longer needed.
