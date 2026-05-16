# HD Research Hub — Gemma 4 Good Hackathon Submission

Single page with every artifact a judge (or the user filing the Kaggle form) needs.

## Track

**Health & Sciences ($10,000)** — *"Bridge the gap between humans and data. Build tools that accelerate discovery or democratize knowledge."*

## TL;DR

A Huntington's Disease research-and-education platform powered by Google Gemma 4. One URL, four pillars:

1. **Understand the disease and navigate it** — agentic chatbot grounded in real PubMed papers, available in 22 Indian languages plus English, with hard medical-redirect guardrails to HDSA / HDBuzz / HDYO.
2. **Run the data and papers yourself** — reproducible Kaggle notebook + open repo, anyone re-executes the full pipeline on a Kaggle GPU.
3. **Generate new hypotheses** — autoresearch loop on a Jetson AGX Orin proposes and scores drug-repurposing candidates; five experiments shipped.
4. **Scout new data automatically** — daily GitHub Actions pipeline ingests PubMed, ClinicalTrials.gov, HDBuzz, Open Targets into the knowledge base.

The only Huntington's Disease entry in the competition. The only research-acceleration platform in a field of end-user assistants.

## Artifacts

| Artifact | Link |
|---|---|
| **Live demo** | https://hdresearch.xyz |
| **Live chatbot** (Gemma 4 agentic + image upload) | https://hdresearch.xyz/chat.html |
| Latency-optimized host (Google Cloud Run, direct URL) | https://hd-research-hub-29376102730.us-central1.run.app |
| Backup mirror (Vercel direct URL) | https://hd-research-agent.vercel.app/chat.html |
| GitHub repo | https://github.com/jravinder/hd-research-agent |
| Kaggle notebook (reproducible) | `notebooks/gemma4_hd_research.ipynb` — to be uploaded to Kaggle |
| Technical write-up | [`docs/HACKATHON.md`](docs/HACKATHON.md) |
| Video walkthrough | To be recorded by the user — see `scripts/record_demo.py` for the scripted Playwright capture (4 scenes: agentic trial question, experiment hypothesis lookup, multimodal figure upload, text medical-advice guardrail) |
| Design spec | [`docs/superpowers/specs/2026-05-14-gemma4-hackathon-design.md`](docs/superpowers/specs/2026-05-14-gemma4-hackathon-design.md) |
| Execution plan | [`docs/superpowers/plans/2026-05-15-gemma4-hackathon.md`](docs/superpowers/plans/2026-05-15-gemma4-hackathon.md) |

## How Gemma 4 is used (one-line each)

1. **Native function calling** in the live chatbot — 5 tools over the HD research KB, tool calls surfaced to the UI.
2. **Multimodal vision** — users upload paper figures and Gemma 4 reads the chart; a vision guardrail catches personal medical images.
3. **Edge inference** — same `src/llm.py` runs on a Jetson AGX Orin via Ollama for the daily pipeline. Backend switched by `HD_LLM_BACKEND`.

## What you do next (2 short bullets — Gemini key is already configured)

1. **Upload the notebook to Kaggle** — open `notebooks/gemma4_hd_research.ipynb`, attach the `google/gemma-4` model under Add Input, push to a new Kaggle notebook attached to the Gemma 4 Good Hackathon competition, Apache 2.0 license.
2. **Hit Submit** on the Kaggle competition page with the live demo URL, the notebook URL, the GitHub repo URL, and the video link.

---

*Gemma is a trademark of Google LLC. This project is AI-generated research analysis, not medical advice.*
