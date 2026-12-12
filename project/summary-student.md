# AI-Powered Lecture Slide Generator

**Author:** Alessandra Vellucci Solari  
**Course:** Cloud Computing, AI & DevOps  
**Instructor:** Professor Gregor von Laszewski  
**Project Repository:** https://github.com/cloudmesh-ai-luc/ale3665

## Project Overview

For my final project, I developed an AI-Powered Lecture Slide Generator to help educators transform existing teaching materials into organized, editable PowerPoint presentations.

My main motivation was to reduce the repetitive work involved in preparing lectures from multiple documents. Generating a presentation is not simply about summarizing text. The system must identify important concepts, avoid repetition, organize ideas in a logical teaching sequence, and preserve enough information for an instructor to verify the content.

The application allows users to upload multiple text-based PDFs or Markdown documents, choose a target audience, specify the number of slides, review a proposed outline, and generate a PowerPoint presentation. It can also generate presentations from a topic prompt.

## AI Implementation

I used **Qwen2.5:7B**, an open-weight language model served through **Ollama**, as the main AI component.

Instead of asking the model to generate an entire presentation in one step, I designed a pipeline that separates document processing, AI-assisted concept extraction, content validation, instructional sequencing, and PowerPoint generation.

The application uses **PyMuPDF** to extract text from PDFs and supports Markdown documents as another input format. The model proposes teaching concepts and supporting evidence from the uploaded materials.

I implemented additional quality controls to reduce duplicate concepts, maintain representation across multiple sources, preserve the requested slide count, and improve the progression from foundational topics to more advanced material.

The final presentation is created using **python-pptx**, making it editable in Microsoft PowerPoint. Source references remain associated with the generated content so instructors can inspect the original material.

## Cloud Computing

An important objective was to demonstrate that the application could operate across different cloud and virtualization environments.

I deployed and functionally tested the application using four platforms:

- **Multipass:** Local Ubuntu virtual machine.
- **Jetstream2:** Research cloud infrastructure using OpenStack.
- **AWS EC2:** Amazon's cloud computing service.
- **Google Compute Engine:** Google's virtual machine infrastructure.

One architectural decision was to separate the web application from the language model. The FastAPI application runs on each virtual machine, while Qwen inference is handled by an Ollama service running on a separate Windows host.

I used SSH tunneling to connect the environments without exposing the model endpoint publicly. This approach allowed me to test the application on relatively small virtual machines without requiring each provider to host a large language model.

## DevOps and Software Engineering

I used **Python, FastAPI, Git, GitHub, pytest, and Linux-based development environments** throughout the project.

I organized the implementation into modules for document extraction, model interaction, lecture planning, quality validation, and presentation export. This made it easier to test individual components and improve the system without redesigning the entire application.

Automated tests were important because I encountered issues involving malformed model responses, repeated concepts, document limits, slide counts, and inference failures.

I also implemented recovery and validation mechanisms for more reliable execution. A common smoke-test workflow was used to verify the application across the four deployment environments.

Configuration files, deployment instructions, regression tests, and recorded test outputs are included in the GitHub repository to support reproducibility.

## Results and Evaluation

The main multicloud evaluation used three PDF lecture documents, an Advanced audience setting, and a requested presentation length of 12 slides.

**All four deployment environments passed the end-to-end functional test.** Each successfully processed the documents, generated an outline representing all three sources, and exported a 12-slide PowerPoint.

A separate demonstration used three original course lectures by Professor von Laszewski covering cloud computing fundamentals, privacy, and networking. I uploaded the three Markdown lectures together and generated one combined, source-aware 12-slide presentation.

The repository includes the resulting PowerPoint, screenshots of the application workflow, and a verification script for this demonstration.

The original four-provider evaluation recorded 46 passing regression tests. Later local development expanded the test suite, with a subsequent run reporting 84 passing tests.

These results demonstrate functional portability and successful presentation generation for the tested scenarios. They do not establish that every generated explanation is factually correct or that one cloud provider performs better than another.

## Challenges and Lessons Learned

One of the most important lessons I learned was that integrating an LLM into an application requires much more than connecting to a model API.

I had to address model-response failures, input-size limitations, source coverage, concept repetition, teaching order, and consistency between generated outlines and final PowerPoint files.

I also learned the importance of distinguishing application deployment from model deployment. Although the application operated across four infrastructures, the model inference remained external to those virtual machines.

This project helped me combine **AI, Cloud Computing, DevOps, and software engineering** into one working application. It also reinforced the importance of validating AI-generated content and designing systems that remain understandable, testable, and maintainable.

## Project Resources

- **GitHub Repository:** https://github.com/cloudmesh-ai-luc/ale3665
- **Final Technical Report:** https://github.com/cloudmesh-ai-luc/ale3665/blob/main/project/project.md
- **Live Documentation:** https://cloudmesh-ai-luc.github.io/ale3665/
- **Three-Lecture Demonstration:** https://cloudmesh-ai-luc.github.io/ale3665/demo/
