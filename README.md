# Alessandra Vellucci

<!-- FINAL-LECTURE-PROJECT-LINKS -->
## AI-Powered Lecture Slide Generator — Final Project

**Final status:** Implementation and end-to-end verification completed
across Multipass, Jetstream2, AWS EC2, and Google Compute Engine.
All four environments successfully generated a 12-slide PowerPoint
from three source PDFs using Qwen2.5:7B via Windows-hosted Ollama.

- [Original project proposal](project/project.md)
- [Final project documentation](project/README.md)
- [Final implementation and evaluation report](project/final_implementation_report.md)
- [10-minute technical demonstration](project/demo_walkthrough.md)
- [Four-provider verification results](deploy/PROVIDER_STATUS.md)

**Validation:** 46 automated regression tests passed.

# ale3665

*  Accounts: [ale3665](https://piazza.com/class/mt5rkdsycb31c3/post/18)

Note:
*  put files in `<repor>/assignments/week3/`
*  Update all YOURREPO

## Week 3

* [ ] Assignment W3.1: VM on Jetstream (Due Sep 17, 2026, 9am)
  * [ ] Start a VM on Jetstream and follow the tutorial provided.
  * [ ] Improve the tutorial while creating pull requests in the lecture notes if you see issues.
  * [ ] Document your activity with a screenshot of the terminal (800x600).
  * [ ] [VM.MD](https://github.com/cloudmesh-ai-luc/YOURREPO/blob/main/assignments/week3/vm.md)


* [ ] Assignment W3.2: VM on Chameleon Cloud (Due Sep 17, 2026, 9am)
  * [ ] Set your preferred time zone in Chameleon settings.
  * [ ] Make sure you have a key in your `.ssh` dir on your laptop and upload the public key to Chameleon.
  * [ ] Explore the portal and browse around to develop a plan first.
  * [ ] Make a reservation not exceeding 1 hour.
  * [ ] Start up a VM using a Chameleon Cloud image for Ubuntu 24.04 using the smallest image size possible.
  * [ ] Document your activity with a screenshot of the terminal (800x600).
  * [ ] [VM.MD](https://github.com/cloudmesh-ai-luc/YOURREPO/blob/main/assignments/week3/vm.md)


* [ ] Assignment W3.3: OPTIONAL: VM on public cloud (Due Sep 17, 2026, 9am)
  * [ ] Optional: Create a VM on a cloud of your choice (AWS, Azure, Google) using the free tier.
  * [ ] Document with screenshots how you created your account, ensuring sensitive information is blurred out.
  * [ ] [VM.MD](https://github.com/cloudmesh-ai-luc/YOURREPO/blob/main/assignments/week3/vm.md)


* [ ] Assignment W3.4: Compare (Due Sep 17, 2026, 9am)
  * [ ] Compare your experience between starting a VM on your local machine vs using Chameleon Cloud.
  * [ ] Put all assignment answers into `<repor>/assignments/week3.md`. [LINK]
  * [ ] [VM.MD](https://github.com/cloudmesh-ai-luc/YOURREPO/blob/main/assignments/week3/vm.md)
     
* [ ] Assignment W3.5: README.md (Due Sep 17, 2026, 9am)
  * [ ] put your link here  [LINK]
     
 * [ ] Assignment W3.6 git from commandline
   * [ ] put the url of a pull request here

## Week 2
  
* [x] Assignment W2.1: Google Account, Piazza Account post cleanup (Due Sep 10, 2026, 9am)
  * [x] Locate your account post in Piazza and add your google account.
  * [x] Correct your Chameleon ID to the registered email.
  * [x] Fix your subject line to `Firstname Lastname (lucid@luc.edu)`.


* [x] Assignment W2.2: GitHub Repository (Due Sep 10, 2026, 9am)
  * [x] Verify that you can write into a file in your assigned GitHub repository.
  * [x] Put something useful into the README such as your first and last name. [LINK]
  * [x] Upload your public key. [LINK]


* [x] Assignment W2.3: Backup Your Computer (Due Sep 10, 2026, 9am)
  * [x] Write a one‑paragraph explanation (4–6 sentences) on why backing up a computer is important. 
  * [x] List three real‑world consequences of not having a backup.
  * [x] Choose one backup method and outline the setup steps.
  * [x] Create a weekly backup schedule (day, time, what to back up).
  * [x] Research an example from cloud computing where a missing backup strategy led to issues and write a short incident case.
  * [x] Submit to `/assignments/week2/backup.md`. [LINK]


* [x] Assignment W2.4: Local VM (Due Sep 10, 2026, 9am)
  * [x] Windows: Install a terminal on Windows (Git Bash/WSL). [Which OS do you have?] Windows, both work
  * [x] Pick a hypervisor (VirtualBox, VMware, Hyper-V, Multipass). [Which?] virtualBox
  * [x] Create and start a minimal VM (e.g., Ubuntu 22.04).
  * [x] Capture proof of login with a terminal screenshot (≤ 800×600 px) showing your prompt and a command.
  * [x] Write/update the tutorial in `assignments/week1/local-vm.md` and save the screenshot as `assignments/week1/vm-login.png`. [LINK/s]
The proof of successful login can be viewed here:
[View the VM login screenshot](assignments/week1/vm-login.png)


* [x] Assignment W2.5: Project proposal (Due Sep 10, 2026, 9am)
  * [x] Start working towards a project proposal and fill out administrative fields and text. [LINK]


# Week 1

  * [x] Assignment W1.1: What hardware do you have? (Past Due) [LINK]
  * [x] Fill out the LUC Hardware Questionnaire.


* [x] Assignment W1.2: Lecture review (Past Due)
  * [x] Review all sections under LECTURES -> INTRODUCTIONS and post questions on Piazza.


* [x] Assignment W1.3: Look over the assignment sections (Past Due)
  * [x] Review all sections under ASSIGNMENTS (Overview and weekly sections).


* [x] Assignment W1.4: Create class accounts (Past Due)
  * [x] Create an account on access-ci.org.
  * [x] Create an account on chameleoncloud.org.
  * [x] Set up a GitHub account.
  * [x] Post account information to Piazza under the accounts category. [LINK]


* [x] Assignment W1.5: Work ahead: Refresh knowledge about Python and Linux (Past Due)
  * [x] Review optional material in the class documentation.


* [x] Assignment W1.6: Improve the Web Site (Past Due)
  * [x] Update errors or notify instructors throughout the semester.

<!-- MULTICLOUD-RESULTS-START -->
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

<!-- MULTICLOUD-RESULTS-END -->
