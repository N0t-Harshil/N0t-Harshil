<div align="center">

<img src="assets/card.svg" alt="Harshil Gorasiya: AI / ML engineer, building AI from scratch" width="100%">

**I build AI from scratch: new architectures, my own training pipelines, small models that run anywhere.**
MSc student in Heilbronn, Germany. I care about numbers I measured myself.

[Portfolio](https://harshil-0011.github.io/My-Portfolio/) · [BHOLE](https://github.com/N0t-Harshil/Bhole) · [Ardan CLI](https://github.com/N0t-Harshil/Ardan-CLI) · [Local Perplex](https://github.com/N0t-Harshil/Local-Perplex)

</div>

## Coming soon

<!-- bhole:start -->
![BHOLE release](https://img.shields.io/badge/BHOLE%20release-16%20days-C8FF2E?style=for-the-badge&labelColor=0B0B0B)

**BHOLE** full release in **16 days**, on 23 December 2026.
<!-- bhole:end -->

## Featured projects

<table>
<tr>
<td width="50%" valign="top">

### [BHOLE](https://github.com/N0t-Harshil/Bhole)
![stars](https://img.shields.io/github/stars/N0t-Harshil/Bhole?style=flat-square&color=C8FF2E&labelColor=0B0B0B) ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) ![PyTorch](https://img.shields.io/badge/-PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)

*It listens to everyone, so everyone can be heard.*
Tiny speech-to-text and text-to-speech models, designed and trained from scratch on a **laptop CPU**: no GPU, no cloud, no borrowed weights.

- **7.4M** params STT: **12.3% WER** on LibriSpeech test-clean
- **105× real time** on CPU with int8 ONNX, about 170 MB RAM
- Multi-voice TTS (247 speakers), trained on data aligned by its own STT

</td>
<td width="50%" valign="top">

### [Ardan CLI](https://github.com/N0t-Harshil/Ardan-CLI)
![stars](https://img.shields.io/github/stars/N0t-Harshil/Ardan-CLI?style=flat-square&color=C8FF2E&labelColor=0B0B0B) ![TypeScript](https://img.shields.io/badge/-TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white) ![Node](https://img.shields.io/badge/-Node.js-339933?style=flat-square&logo=node.js&logoColor=white)

An autonomous coding agent for your terminal. It reads your code, edits files, runs tests and iterates until the task is done.

- **0** runtime dependencies: HTTP streaming, MCP, LSP and the terminal UI all built on Node's standard library
- **8.1 ms** overhead per agent step, **144 ms** cold start
- **35** built-in tools, **8** LLM providers, or fully offline with Ollama

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [Local Perplex](https://github.com/N0t-Harshil/Local-Perplex)
![stars](https://img.shields.io/github/stars/N0t-Harshil/Local-Perplex?style=flat-square&color=C8FF2E&labelColor=0B0B0B) ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)

A private, local-first AI research assistant. It searches the web and your own documents and writes cited answers.

- **17× better retrieval**: 0.654 nDCG@10 on BEIR SciFact, within 2% of Anserini BM25
- **26** LLM providers, **7** search backends, no telemetry
- Knowledge-graph memory: **18 ms** recall over 4,238 nodes

</td>
<td width="50%" valign="top">

### [Anvitha RAG](https://github.com/N0t-Harshil/Anvitha-RAG)
![stars](https://img.shields.io/github/stars/N0t-Harshil/Anvitha-RAG?style=flat-square&color=C8FF2E&labelColor=0B0B0B) ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Ollama](https://img.shields.io/badge/-Ollama-000000?style=flat-square&logo=ollama&logoColor=white)

Turns your documents into a vault of linked Markdown notes and answers questions from that vault only.

- Every answer cites the **page** of the original file
- Every sentence is **checked against the vault** before you see it
- Runs locally with Ollama, or with 10+ hosted providers

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [Ekdant](https://github.com/N0t-Harshil/Ekdant-LLM): MSc thesis
![stars](https://img.shields.io/github/stars/N0t-Harshil/Ekdant-LLM?style=flat-square&color=C8FF2E&labelColor=0B0B0B) ![PyTorch](https://img.shields.io/badge/-PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)

Does a parallel *debate sandbox* layer help a language model reason? It is tested on medical QA on top of SmolLM2-135M, against the plain backbone.

- Thesis at Hochschule Heilbronn
- **346** tests, pure PyTorch, A/B configs
- 66 cited papers annotated in the vault

</td>
<td width="50%" valign="top">

### [Raslila](https://github.com/N0t-Harshil/Raslila-LLM) and [Dhara](https://github.com/N0t-Harshil/Dhara-Model)
![stars](https://img.shields.io/github/stars/N0t-Harshil/Dhara-Model?style=flat-square&color=C8FF2E&labelColor=0B0B0B) ![PyTorch](https://img.shields.io/badge/-PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white) ![CUDA](https://img.shields.io/badge/-CUDA-76B900?style=flat-square&logo=nvidia&logoColor=white)

Experiments in new LLM architectures.

- **Raslila:** a brain-inspired 3D grid of transformer blocks, in a matched scaling study against a standard transformer (50M → 1B)
- **Dhara:** a non-transformer, workspace-centric LLM with O(1) memory in sequence length, trained on 4× A100 (292 tests)

</td>
</tr>
</table>

<details>
<summary><b>Earlier projects</b></summary>

- [AI-Powered Video Upscaling](https://github.com/N0t-Harshil/AI-Powered-Video-Upscaling-Windows-Application): Windows app
- [MNIST MLOps](https://github.com/N0t-Harshil/MNIST-MLOps--Incremental-Model-Training-and-Web-Monitoring-System): incremental training with web monitoring
- [Vehicle Detection and Counting](https://github.com/N0t-Harshil/Vehical-Detection-and-counting-app)
- [Age and Gender Prediction](https://github.com/N0t-Harshil/Age-and-Gender-Prediction)
- [AI Chatbot with Prompt Engineering](https://github.com/N0t-Harshil/Ai-Chatbot-using-prompt-engineering)
- [Online Voting on a Self-Made Blockchain](https://github.com/N0t-Harshil/Online-voting-system-using-self-made-blockchain-in-python)

</details>

## Tools I use

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=node.js&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![ONNX](https://img.shields.io/badge/ONNX-005CED?style=for-the-badge&logo=onnx&logoColor=white)
![Hugging Face](https://img.shields.io/badge/Hugging%20Face-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
![CUDA](https://img.shields.io/badge/CUDA-76B900?style=for-the-badge&logo=nvidia&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)

<div align="center"><sub>The card and the countdown refresh every day through GitHub Actions.</sub></div>
