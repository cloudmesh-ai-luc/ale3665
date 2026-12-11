# Three-Lecture Course Demonstration

This is the **combined three-lecture demonstration** for the AI-Powered Lecture Slide Generator. It uses three actual course lectures by Professor Gregor von Laszewski, generates **one unified source-aware PowerPoint**, and documents the workflow with **screenshots captured from the actual application**.

## Original lecture sources

| Course lecture | Official page | Local file (downloaded, not committed) |
|---|---|---|
| Introduction to Cloud Computing | [Official lecture](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/cloud/fundamentals/introduction/) | `demo/inputs/Cloud_Computing_Introduction.md` |
| Privacy Concerns in the Cloud | [Official lecture](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/cloud/topics/privacy/) | `demo/inputs/Cloud_Privacy.md` |
| Networking for Cloud Computing | [Official lecture](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/network/network/) | `demo/inputs/Cloud_Networking.md` |

The source Markdown is downloaded from the professor's public `cloudmesh-ai/cloudmesh-ai-lecture` repository by `demo/download_three_lectures.py`. Do not commit the downloaded source files without checking redistribution permission. No private student material is used.

## Download the actual lectures

From the repository root with the lecture-generator virtual environment active:

```bash
python demo/download_three_lectures.py
ls -lh demo/inputs/Cloud_Computing_Introduction.md demo/inputs/Cloud_Privacy.md demo/inputs/Cloud_Networking.md
```

## Start the self-hosted application

```bash
cd ~/ale3665
source ~/.venvs/lecture-slide-generator/bin/activate
curl -fsS http://127.0.0.1:11434/api/tags
export OLLAMA_URL=http://127.0.0.1:11434
export OLLAMA_MODEL=qwen2.5:7b
export LECTURE_PLANNER=v07
export LECTURE_QUALITY=v08
export LECTURE_DESIGN=v08
PYTHONPATH=src python -m uvicorn lecture_slide_generator.main:app --host 127.0.0.1 --port 8005
```

The example uses Windows Ollama and a WSL FastAPI server with a private localhost endpoint. Do not publicly expose Ollama or the development server. Large-document inference can take substantial time; for the 10-minute presentation, prepare the verified result and screenshots in advance and show the application workflow live without depending on inference finishing during class.

## Run the combined upload

Open `http://127.0.0.1:8005/lecture-workspace` and choose **Generate from Documents**.

| Setting | Value |
|---|---|
| Title (entered by instructor) | `Cloud Computing: Foundations, Privacy, and Networking` |
| Audience | `Advanced` |
| Slides (including title) | `12` |
| Upload | **All 3** Markdown files together, not 3 separate runs |
| Action 1 | `Analyze Documents and Build Outline` |
| Action 2 | `Generate PowerPoint from Approved Outline` |

The generated outline should draw on all three lectures: cloud fundamentals/service models; cloud privacy and shared responsibility; networking foundations and cloud networks. The application must retain source citations. If it cannot extract enough distinct source-backed teaching units, it must report the shortage rather than invent slides. An instructor may review the output, but the demonstration is intended to show automatic first-pass generation.

## Evidence: capture real screenshots

Save **actual** Windows screenshots (Snipping Tool, `Win + Shift + S`, then save each) with these exact names:

1. `01_three_lectures_selected.png` — Generate from Documents showing **all three selected files**, the entered title, audience and slide count.
2. `02_combined_outline.png` — The resulting outline; show that all three source IDs are represented (may require more than one screenshot if the outline is long).
3. `03_powerpoint_result.png` — The actual generated combined PowerPoint open in Microsoft PowerPoint, with visible slide thumbnails and a source footer.

Copy the images to `docs/assets/demo/` inside the repository. Screenshots must be genuine and should not expose credentials, personal details or internal network information.

Save the generated file in `demo/results/Cloud_Computing_Privacy_Networking_Demo.pptx`. Use the PowerPoint actually produced from **all three source documents**, not a previous one-lecture deck.

## Verify and publish documentation

```bash
python demo/verify_three_lecture_demo.py
python demo/verify_three_lecture_demo.py --publish-evidence
```

The first command verifies **12 slides** and that all three source filenames appear in the presentation. The second requires all three real screenshots and updates the MkDocs screenshot section in `docs/demo.md`. Both commands fail rather than publishing unsupported success claims. They do not independently establish factual correctness or visual quality.

## Limitations and verification scope

- Markdown tables, diagrams, and linked images are not visually interpreted like an instructor would; the app works primarily from extracted text.
- Total input is limited by the application's character and section caps; long runs may encounter recoverable Ollama inference errors.
- Previous single-lecture examples prove a different scenario. **Do not claim the three-lecture integration is verified until it has been run successfully and its result inspected.**
- The four-provider VM smoke checks reported elsewhere in the project are not evidence that this particular three-document inference task was tested on all four cloud environments.
