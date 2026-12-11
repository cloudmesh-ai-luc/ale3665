# Demo — Combining Three Course Lectures into One PowerPoint

This reproducible demonstration uses **three original course lectures by Professor Gregor von Laszewski** as input to the AI-Powered Lecture Slide Generator. The goal is to show how an instructor can upload multiple Markdown lectures, have Qwen propose a unified source-aware teaching outline, and export **one editable PowerPoint**.

## Original course materials

| Source | Original lecture |
|---|---|
| Cloud Computing Introduction | [Introduction to Cloud Computing](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/cloud/fundamentals/introduction/) |
| Cloud Privacy | [Privacy Concerns in the Cloud](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/cloud/topics/privacy/) |
| Cloud Networking | [Networking for Cloud Computing](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/network/network/) |

The original Markdown is retrieved using `python demo/download_three_lectures.py` from the professor's official course repository. The input files are kept local, rather than republished in this project.

## Workflow

1. Start the FastAPI application and local Ollama/Qwen model.
2. Open **Generate from Documents** and upload all three Markdown lectures **together**.
3. Enter the presentation title **Cloud Computing: Foundations, Privacy, and Networking**, select an **Advanced** audience, and request **12 total slides**.
4. Click **Analyze Documents and Build Outline**. The application extracts source-backed teaching units, applies quality controls and proposes a unified sequence across the three sources.
5. Inspect the source IDs in the outline and export an editable PowerPoint.
6. Verify the total slide count, coverage of all three lectures, content readability and source-section footers.

An instructional demonstration should not claim the model is always accurate; source references are traceability aids and should be checked before classroom teaching.

## Screenshot evidence and output

<!-- THREE_LECTURE_EVIDENCE_START -->

**1. Three lecture files selected in Generate from Documents**

![Three lecture files selected in Generate from Documents](assets/demo/01_three_lectures_selected.png)

**2. Qwen-generated outline using all three sources**

![Qwen-generated outline using all three sources](assets/demo/02_combined_outline.png)

**3. Generated combined PowerPoint opened in PowerPoint**

![Generated combined PowerPoint opened in PowerPoint](assets/demo/03_powerpoint_result.png)

**Verified PowerPoint:** [Cloud Computing, Privacy and Networking demo](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/demo/results/Cloud_Computing_Privacy_Networking_Demo.pptx)

<!-- THREE_LECTURE_EVIDENCE_END -->

## Reproduce the demonstration

See the repository's [three-lecture demo instructions](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/demo/README.md), [source downloader](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/demo/download_three_lectures.py) and [PPTX/evidence validator](https://github.com/cloudmesh-ai-luc/ale3665/blob/main/demo/verify_three_lecture_demo.py).

The application accepts Markdown and text-extractable PDFs, but large-document inference can fail or take longer than a classroom presentation slot. The previous single-lecture example and cloud-provider smoke tests do **not** by themselves verify this combined three-lecture result.
