# Alessandra Vellucci

<!-- FINAL-LECTURE-PROJECT-LINKS -->
## AI-Powered Lecture Slide Generator — Final Project

**Final status:** Implementation and end-to-end verification completed
across Multipass, Jetstream2, AWS EC2, and Google Compute Engine.
All four environments successfully generated a 12-slide PowerPoint
from three source PDFs using Qwen2.5:7B via Windows-hosted Ollama.

- [Original project proposal](project/midterm.md)
- [Final project documentation](project/project.md)
- [Final implementation and evaluation report](project/final_implementation_report.md)
- [Four-provider verification results](deploy/PROVIDER_STATUS.md)

**Validation:** 46 automated regression tests passed.

# ale3665

**Course repository:** [cloudmesh-ai-luc/ale3665](https://github.com/cloudmesh-ai-luc/ale3665)  
**Piazza account post:** [ale3665](https://piazza.com/class/mt5rkdsycb31c3/post/18)

## Course overview and documentation

This repository maintains my weekly cloud computing and DevOps assignments, infrastructure experiments, and individual AI development project. The original Week 1–4 assignment checklists and associated evidence are preserved below.

| Resource | Description |
| --- | --- |
| [Weekly DevOps status](assignments/STATUS.md) | Detailed chronological progress, tests, contributions, limitations, and project priorities |
| [Individual project proposal](project/project.md) | AI-Powered Lecture Slide Generator requirements, architecture, and evaluation plan |
| [Week 3 documentation](assignments/week3/vms.md) | Virtual machine exercises and evidence |
| [Week 4 documentation](assignments/week4/README.md) | Local, Jetstream2, Chameleon, and Python exercises |
| [Cloudmesh AI VM contributions](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pulls?q=is%3Apr+author%3Aale3665) | Upstream pull request history |
| [Cloudmesh smoke-test results PR #6](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/6) | Submitted Multipass and Jetstream2 evidence |

## Final Cloudmesh VM contribution status — December 8, 2026

Following the instructor's guidance, I am concluding further upstream Cloudmesh AI VM development contributions and focusing on my **AI-Powered Lecture Slide Generator**. Throughout the semester, I contributed to provider configuration, CLI diagnostics, VM lifecycle validation, error handling, regression tests, and GitHub reviews for local, research, and public-cloud environments.

My latest contribution, [PR #199 — Chameleon VM deletion targeting and floating-IP ownership safety](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/199), targets the professor's `class` branch. Its changes remove unsafe deletion fallbacks, verify VM identities, and reuse the verified server during floating-IP cleanup. **Local validation:** 14 passing Chameleon unit tests, 126 passing tests in the complete unit suite, and a mocked wildcard-matching check. **No live Chameleon deletion was performed for this PR**, and submission is not equivalent to an upstream merge.

Earlier infrastructure evidence includes a successful local Multipass smoke benchmark and documented Jetstream2 manual and adapted smoke testing in [results PR #6](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/pull/6). Chameleon KVM@TACC live provisioning attempts encountered scheduling failures, so a complete Chameleon lifecycle benchmark was not verified. AWS and Google Cloud provider tests and diagnostics should not be represented as new live-cloud smoke benchmarks. A separate smoke-test cleanup safety investigation remains **unfinished and unsubmitted**; I will not pursue additional upstream VM changes for this course phase.

For the full dated record, original PR links, individual test details, and limitations, see [assignments/STATUS.md](assignments/STATUS.md).

## Individual project — AI-Powered Lecture Slide Generator

**Current priority:** Develop, validate, demonstrate, and document a lecture-slide generation application for educators. The intended workflows are generation from a topic prompt and adaptation of existing lecture PDFs, including multiple PDFs in a single request. Planned capabilities include configurable audience level, slide count and style, structured slide content, content-preservation checks, presentation export, and integration with a self-hosted open-weight LLM.

| Component | Selected approach |
| --- | --- |
| Development | Windows / Ubuntu WSL2, Python |
| Application | FastAPI backend and browser-based frontend |
| LLM | Open-weight model through Ollama or a compatible hosted endpoint |
| Inputs | Lecture topic or uploaded PDF materials |
| Infrastructure evaluation | Multipass, Jetstream2, AWS, and Google Cloud |

Work remaining includes end-to-end application tests, PDF-grounding quality checks, model inference validation, deployment evidence, and the final presentation. The four-provider deployment and evaluation goals are **project milestones, not claims of completed deployment**. Details: [project/project.md](project/project.md).

---

## Weekly assignment archive

## Week 4 Tasks (Due Sep 24, 2026, 9am)

### Assignment W4.1: VM on Local Machine via Makefile

- [x] Pick a local VM framework and ensure it is installed.
  - Selected Oracle VirtualBox on Windows 11.
  - Used the existing `Ubuntu-VM` instance.
  - Managed VirtualBox from WSL2 using `VBoxManage.exe`.

- [x] Write a Makefile with all necessary targets to manage a single VM.
  - Created `assignments/week4/local/Makefile`.
  - Implemented targets for listing, starting, stopping, pausing, resuming, resetting, and inspecting virtual machines.
  - Successfully tested `make help`, `make list`, `make status`, `make start`, and `make running`.

- [x] Configure/determine how to manage multiple machines.
  - Implemented a configurable `VM` variable.
  - Example: `make status VM=Another-VM`.

- [x] Organize different Makefiles for different local and cloud environments using directories.
  - Organized the assignments into separate directories:
    - `assignments/week4/local/`
    - `assignments/week4/jetstream/`
    - `assignments/week4/chameleon/`
    - `assignments/week4/python/`

**Documentation:** [Local VM Makefile](assignments/week4/local/Makefile)

### Assignment W4.2: VM on Jetstream2

- [x] Install the OpenStack command-line client.
  - Installed `python-openstackclient` using pipx.
  - Configured authentication using OpenStack application credentials.
  - Verified connectivity using OpenStack CLI commands.

- [x] Write a Makefile with all necessary targets to manage a single VM.
  - Created `assignments/week4/jetstream/Makefile`.
  - Implemented VM lifecycle management, status inspection, and floating-IP management.
  - Added safeguards against accidental deletion of the semester VM.

- [x] Configure/determine how to manage multiple machines.
  - Implemented configurable VM names using the `VM` variable.
  - Verified the existing Jetstream2 virtual machine.
  - Used Ubuntu 24.04, the `m3.tiny` flavor, and SSH authentication.

- [x] Check your work into your repository.
  - Committed the Jetstream2 Makefile and supporting files.
  - Verified the files are available on the GitHub `main` branch.

**Documentation:** [Jetstream2 Makefile](assignments/week4/jetstream/Makefile)

### Assignment W4.3: VM on Chameleon Cloud

- [x] Install the OpenStack command-line client.
  - Used the existing OpenStack CLI installation.
  - Installed the Chameleon reservation plugin.
  - Configured Chameleon authentication through OpenStack application credentials.

- [x] Install python-chi.
  - Created a dedicated Python virtual environment using `venv`.
  - Installed `python-chi` using pip.
  - Verified the installation through a successful Python import.

- [x] Write a Makefile with all necessary targets to manage a single VM.
  - Created `assignments/week4/chameleon/Makefile`.
  - Implemented reservation management, VM lifecycle operations, information retrieval, and floating-IP management.
  - Validated non-destructive commands to avoid unnecessary cloud resource consumption.

- [x] Configure/determine how to manage multiple machines.
  - Implemented configurable VM names.
  - Configured Ubuntu 24.04, the `m1.small` flavor, SSH keys, networking, and security groups.
  - Included resource reservation and lease-management support.

- [x] Check your work into your repository.
  - Committed the Chameleon Cloud Makefile and supporting files.
  - Verified the files are available on the GitHub `main` branch.

**Documentation:** [Chameleon Makefile](assignments/week4/chameleon/Makefile)

### Assignment W4.4: Review Python

- [x] Set up a Python virtual environment using venv or pyenv.
  - Created a dedicated Python virtual environment using `python3 -m venv`.
  - Used `venv` instead of Conda or Miniconda.

- [x] Ensure the OpenStack command-line tool is installed via pipx.
  - Installed `python-openstackclient` using pipx.

- [x] Review using pip install and pipx install.
  - Used pip for Python project dependencies.
  - Used pipx for standalone command-line applications.

- [x] Review import statements and os.system.
  - Created a Python program demonstrating `os.system()` and shell command execution.

- [x] Review how to create a `__main__` block.
  - Implemented the `if __name__ == "__main__":` entry-point pattern.

- [x] Review how to write a function.
  - Defined and executed reusable Python functions.

- [x] Review how to pass command-line arguments using click.
  - Implemented a Click-based command-line interface.
  - Tested argument passing and command options.

- [x] Review how to run shell commands from Python using os.system() and subprocess.run().
  - Implemented and successfully tested both approaches.

- [x] Did the assignment take more than 3 hours?
  - [x] Yes
  - [ ] No
  - The Python review and environment setup required more than three hours.

**Documentation:** [Python Review](assignments/week4/python/review.py)

**Week 4 README:** [Week 4 Documentation](assignments/week4/README.md)

---

## Week 3 Tasks (Due Sep 17, 2026, 9am)

### Assignment W3.1: VM on Jetstream2

- [x] Start a VM on Jetstream and follow the tutorial provided.
  - Created a Jetstream2 virtual machine using OpenStack Horizon.
  - Selected an Ubuntu 24.04 image.
  - Configured SSH authentication, networking, and a floating IP address.
  - Successfully connected to the virtual machine using SSH.
  - Verified the operating system with Linux terminal commands.

- [ ] Improve the tutorial while creating pull requests in the lecture notes if issues are identified.
  - No lecture-notes improvement pull request has been confirmed.

- [x] Document activity with a screenshot of the terminal.
  - Uploaded `jetstream.png`.
  - Terminal screenshot is included in the repository.

- [x] Provide VM documentation.
  - [Jetstream2 VM Documentation](assignments/week3/vms.md)
  - [Jetstream2 Screenshot](assignments/week3/jetstream.png)

### Assignment W3.2: VM on Chameleon Cloud

- [x] Set your preferred time zone in Chameleon settings.
  - Configured the preferred time zone in the Chameleon Cloud portal.

- [x] Make sure you have an SSH key in your laptop's `.ssh` directory and upload the public key to Chameleon.
  - Configured SSH public-key authentication.
  - Used the configured key pair for remote access.

- [x] Explore the Chameleon portal and develop a plan.
  - Explored the KVM@TACC environment.
  - Reviewed available VM images, compute flavors, networking, and reservation options.

- [x] Make a reservation not exceeding 1 hour.
  - Created a one-hour reservation using the `m1.small` flavor.
  - Configured the required compute resources before launching the VM.

- [x] Start a VM using a Chameleon Ubuntu 24.04 image with the smallest suitable image size.
  - Created `avellucci-chameleon-vm`.
  - Used the `CC-Ubuntu24.04` image and `m1.small` flavor.
  - Configured SSH access, networking, security groups, and a floating IP.
  - Successfully connected to the virtual machine.

- [x] Document activity with a screenshot of the terminal.
  - Uploaded `chameleon.png`.
  - Terminal screenshot is included in the repository.

- [x] Provide VM documentation.
  - [Chameleon VM Documentation](assignments/week3/vms.md)
  - [Chameleon Screenshot](assignments/week3/chameleon.png)

### Assignment W3.3: OPTIONAL — VM on Public Cloud

- [x] Create a VM on a public cloud using a Free Tier eligible configuration.
  - Selected Amazon Web Services (AWS).
  - Created an Amazon EC2 instance running Ubuntu Server 24.04 LTS.
  - Selected the `t3.micro` instance type.
  - Configured SSH access, a security group, and a public IP address.
  - Successfully connected to the instance through SSH.
  - Verified the operating system using Linux terminal commands.

- [x] Document VM creation with screenshots.
  - Uploaded `aws-terminal.png`.
  - Documented the virtual machine configuration and terminal verification.

- [x] Provide VM documentation.
  - [AWS EC2 VM Documentation](assignments/week3/vms.md)
  - [AWS Terminal Screenshot](assignments/week3/aws-terminal.png)

### Assignment W3.4: Compare

- [x] Compare the experience of starting a VM locally versus using Chameleon Cloud.
  - Compared local Oracle VirtualBox with Chameleon Cloud.
  - Evaluated VM configuration, resource allocation, networking, SSH access, and reservation requirements.
  - Extended the comparison to Jetstream2 and AWS EC2.

**Comparison Summary:**

| Platform | Advantages | Limitations |
|----------|------------|-------------|
| VirtualBox | Complete control over local VM configuration | Consumes local CPU, RAM, and storage |
| Jetstream2 | Preconfigured Ubuntu images, OpenStack support, remote access | Requires cloud authentication and network configuration |
| Chameleon Cloud | Research-oriented infrastructure with reservations | Requires advance resource planning and lease management |
| AWS EC2 | Integrated deployment and flexible cloud infrastructure | Requires monitoring of resource usage and potential charges |

**Conclusion:**

VirtualBox provides direct control over virtual hardware and operating-system installation. Jetstream2 simplifies VM deployment through preconfigured images and OpenStack services. Chameleon Cloud introduces explicit resource reservations and additional planning requirements. AWS EC2 offers a streamlined public-cloud deployment process but requires careful monitoring of resource consumption and potential charges.

All four platforms successfully supported Ubuntu-based virtual machines, demonstrating different approaches to virtualization, cloud infrastructure management, and remote access.

- [x] Put all assignment answers into the repository documentation.
  - Week 3 and Week 4 assignment checklists are maintained in the main `README.md`.
  - Detailed Week 3 VM documentation is available in `assignments/week3/vms.md`.

- [x] Provide VM documentation.
  - [Week 3 VM Documentation](assignments/week3/vms.md)

### Assignment W3.5: README.md

- [x] Include assignment documentation in the main README.md.
  - Maintained one central `README.md` containing the weekly assignments.
  - Included Week 3 and Week 4 tasks, completion checklists, descriptions, and documentation links.
  - Organized supporting files in their respective assignment directories.

**Repository:** [ale3665](https://github.com/cloudmesh-ai-luc/ale3665)

**Main README:** [README.md](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/README.md)

**Week 3 Documentation:** [vms.md](assignments/week3/vms.md)

**Week 4 Documentation:** [README.md](assignments/week4/README.md)

### Assignment W3.6: Git from Command Line

- [x] Work with a fork using GitHub.
  - Verified existing forked repositories under the GitHub account.

- [x] Practice `git clone`.
  - Practiced cloning and accessing Git repositories using the command line.

- [x] Practice `git commit -a`.
  - Practiced committing changes to tracked files.

- [x] Practice `git commit -m`.
  - Created Git commits with descriptive messages.

- [x] Practice `git push`.
  - Pushed repository changes to GitHub.

- [x] Practice `git pull`.
  - Successfully executed `git pull origin main`.
  - Verified that the remote branch was already up to date.

- [x] Create a pull request using GitHub.
  - Completed the pull-request exercise.

- [x] Accept or merge a pull request.
  - Completed the pull-request workflow.

- [x] Configure Git username and email.
  - Verified Git username and email configuration.

- [x] Document Git command-line operations.
  - Verified Git version 2.43.0.
  - Verified the repository's remote configuration.
  - Reviewed commit history using `git log`.
  - Verified branch management using `git branch`.
  - Captured and uploaded terminal evidence.

**Documentation:**
- Repository: `cloudmesh-ai-luc/ale3665`
- Environment: WSL2 Ubuntu
- Git version: 2.43.0
- Verified Git commands, repository configuration, commits, and synchronization.

**Screenshot:** [Week 3 Assignment 3.6 — Git Command Line](assignments/week3/week3_assignment_3.6.png)

**Pull Request:** Completed; add the PR URL if required by the professor.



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

## Demo — professor's Cloud Computing Introduction lecture

This repository includes a reproducible **one-lecture Markdown demo** using the original
[Cloud Computing Introduction](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/cloud/fundamentals/introduction/)
from Professor Gregor von Laszewski's course. It demonstrates mixed-format-ready staged
source processing, an instructor-reviewable outline, and editable PowerPoint export.

- [**Demo instructions and verification checklist**](demo/README.md)
- [Demo page on the project website](https://cloudmesh-ai-luc.github.io/ale3665/demo/)
- [Download original lecture Markdown](https://github.com/cloudmesh-ai/cloudmesh-ai-lecture/blob/main/docs/section/cloud/fundamentals/introduction.md)

The original four-provider results concern the previously verified PDF-only configuration.
The new Markdown release should be tested separately before making cross-cloud claims.
