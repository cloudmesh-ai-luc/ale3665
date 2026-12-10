# Final lecture generator: four-provider deployment and verification

## Architecture and truthful verification

**One application, four infrastructure targets:** Multipass (local Ubuntu VM), Jetstream2 (OpenStack), Amazon EC2, and Google Compute Engine. These run the **same FastAPI application and Ollama/Qwen inference interface**. Provider-specific steps provision/authorize VMs; application deployment and smoke testing stay common. Prior `cmx` unit tests or `doctor` output are **not** equivalent to a verified end-to-end deployment.

No provider is marked deployed by this kit. A passing smoke report is required for each provider separately. `--full` requires functioning local/private Ollama inference and adequate memory. Use the exact CLI provider names from your own `cmx vm doctor --help` / `cmx vm list --help` rather than assuming Cloudmesh labels match the labels used here.

## One common deployment procedure, on each Ubuntu 24.04 VM

The cloud providers may charge for VMs, IP addresses, storage and network transfer. Verify quota and costs, especially CPU/GPU RAM for Qwen2.5:7b. Do not provision expensive GPU VMs just to run a web smoke test. Never share credentials or expose Ollama port 11434 publicly.

1. Install Docker Engine and Docker Compose plugin using your VM's approved installation procedure. Verify `docker compose version` and `docker version`. Ensure your cloud security rules allow SSH access only from an authorized IP or use a secure provider tunnel. **Do not expose port 8000 or 11434 to the Internet**.
2. Clone your project's updated GitHub branch onto the VM (the VM cannot see local unpushed commits). `git clone <YOUR_REPO_URL>` then `git checkout <YOUR_PUSHED_FINAL_BRANCH>`. Do not put access tokens in command arguments or repository files.
3. From the project root, start the containerized FastAPI + Ollama stack:

   ```bash
   docker compose -f deploy/compose.cloud.yml up -d --build
   docker compose -f deploy/compose.cloud.yml exec ollama ollama pull qwen2.5:7b
   docker compose -f deploy/compose.cloud.yml ps
   curl -f http://127.0.0.1:8000/health
   ```

4. Keep the VM's app and model ports private. Open an SSH tunnel from the computer where you will run the smoke script, forwarding local 8000 to the VM's 127.0.0.1:8000. Then run the same checks for each provider. If you have multiple tunnels open simultaneously, use different local ports (8001, 8002, etc.).

5. Use the shared test runner from your local checkout:

   ```bash
   python deploy/provider_smoke.py --provider PROVIDER --url http://127.0.0.1:8000 --output reports/PROVIDER_health.json
   python deploy/provider_smoke.py --provider PROVIDER --url http://127.0.0.1:8000 --full --slides 12 \
     --pdf /path/to/Lecture_01_AI_Foundations.pdf \
     --pdf /path/to/Lecture_02_Machine_Learning_Basics.pdf \
     --pdf /path/to/Lecture_03_Responsible_AI_Applications.pdf \
     --output reports/PROVIDER_full.json
   ```

`PROVIDER` must be one of: `multipass`, `jetstream2`, `aws`, `google-cloud`. The smoke script emits an evidence report and returns a nonzero code if a check fails. Only after a passing `--full` report should you claim full PDF-to-PPTX verification on that provider. `reports/` may contain endpoint details; inspect before publishing. Full mode uploads the PDFs you specify, so use non-sensitive sample materials.

## Provider-specific VM discovery and SSH tunnel

These are discovery/access workflows, **not** promises that corresponding VMs already exist.

### 1. Multipass (local VM)

- `multipass version` and `multipass list`.
- If you already have a suitable Ubuntu VM, use it. Otherwise `multipass launch 24.04 --name lecture-multipass --cpus 4 --memory 12G --disk 30G` is an **optional resource-consuming command**; ensure Windows/WSL has enough free RAM/disk and the host can spare it.
- Copy/clone your project into the VM; `multipass exec lecture-multipass -- bash -lc 'cd ~/ale3665 && docker compose -f deploy/compose.cloud.yml ps'` if repository is at that location.
- For local Multipass, `multipass info lecture-multipass` provides VM address. Use `ssh -L 8000:127.0.0.1:8000 <VM_USER>@<VM_IP>` with your actual authorized SSH user/key, or run smoke checks **inside** the VM using `multipass exec`, avoiding an SSH tunnel.
- Verify provider with `python deploy/provider_smoke.py --provider multipass ...`.

### 2. Jetstream2 (OpenStack)

- After loading your authorized OpenStack credential environment, run `openstack server list` and `openstack floating ip list`. Confirm project allocation, security groups, and SSH keys in the Jetstream2 portal.
- Use `ssh -L 8000:127.0.0.1:8000 <IMAGE_USER>@<FLOATING_IP>`; the default SSH user varies by image. Use the authorized user's private key.
- Verify using `--provider jetstream2`.
- Jetstream2 docs: https://docs.jetstream-cloud.org/ui/cli/launch/ .

### 3. AWS (EC2)

- Verify the active account: `aws sts get-caller-identity`. List running instances: `aws ec2 describe-instances --filters Name=instance-state-name,Values=running --query 'Reservations[].Instances[].[InstanceId,PublicIpAddress,State.Name]' --output table`.
- Limit the security group's SSH rule to your IP, or use an approved SSM/private access method. From your machine: `ssh -i /path/to/key.pem -L 8000:127.0.0.1:8000 <IMAGE_USER>@<EC2_IP>`.
- Verify with `--provider aws`.
- AWS docs: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-to-linux-instance.html .

### 4. Google Cloud (Compute Engine)

- Verify project/account: `gcloud auth list`, `gcloud config get-value project`. List instances: `gcloud compute instances list`.
- For a running VM, use `gcloud compute ssh <INSTANCE_NAME> --zone=<ZONE> -- -L 8000:127.0.0.1:8000` (or authorized IAP tunneling when needed).
- Verify with `--provider google-cloud`.
- Google docs: https://docs.cloud.google.com/compute/docs/connect/standard-ssh .

## What to show during the professor's 10-minute technical walkthrough

- Show the actual app architecture: browser → FastAPI → PyMuPDF → Qwen via local Ollama → source-backed teaching units → deterministic quality/ordering → instructor review → python-pptx.
- Show `PYTHONPATH=src python -m pytest -q tests/` and actual current results.
- Show each provider's **real** health/full report; report missing providers as *not yet verified*, not as deployed.
- Explain the trade-off: same code on all four clouds; infrastructure, cost, available GPU and network access differ. Ollama must be reachable privately from the app instance. A working `/health` endpoint does not prove model generation works.
- Show a pre-generated PPTX as a demo fallback if inference is slow. End by stopping/terminating chargeable cloud resources when finished.

## Important limitations

This kit does not provision cloud resources or move your local Ollama instance into them automatically. Cloud VM creation requires credentials, quota, cost approval, and network permissions. Container deployment has not been verified on your actual four VMs. A source quotation is traceability, **not** mathematical proof of factual entailment.
