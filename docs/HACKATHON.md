# HD Research Hub — Gemma 4 Good Hackathon Submission

Historical submission narrative from May 2026. Competition positioning, deployment topology, model names, latency figures and operational observations below describe that submission period, not a verified current deployment. The notebook reproduction notes have been corrected against its code cells; **GPU execution is unverified**.

**Verification corrections:** the original statements below that every pipeline
run adds chunks, that the KB refreshed every 24 hours, and that every answer is
grounded are not established guarantees. Discovery and passage indexing were
separate; the bounded indexing integration is documented in
[the ingestion receipt](evidence/ingestion-366/README.md). Citation checks do not
establish claim-level correctness, and a scheduled workflow does not establish
successful execution. See the [current README](../README.md) for supported
workflows and reproduction limits.

**Track:** Health & Sciences ($10,000). *"Bridge the gap between humans and data. Build tools that accelerate discovery or democratize knowledge."*

**Disease:** Huntington's Disease — the only Huntington's entry in the competition.

## The question

Can AI compound the slow loop of Huntington's Disease research — paper by paper, day after day — instead of replacing it? And in the same place where researchers compound, can a person who just got an HD diagnosis (or who lives with someone who did) safely understand what the science actually says?

## Four pillars

The Health & Sciences track asks two things: *bridge humans and data*, and *democratize knowledge*. HD Research Hub does both, on the same KB, at the same URL, for four kinds of people:

### 1. Understand the disease and navigate it

Anyone — patient, caregiver, newly-diagnosed family member, curious clinician — can land on [hdresearch.xyz/chat.html](https://hdresearch.xyz/chat.html) and ask plain-language questions ("what is somatic CAG expansion?", "what trials are open?", "what's the state of HTT lowering?"). Every answer is grounded in real PubMed papers and cites the PMID inline. Available in **22 Indian languages** via Sarvam AI plus English.

Explicit personal medical decisions such as "should I take X?" or "should I get tested?" are screened by deterministic English intent rules before inference. Uploaded images have a separate model-based screening step. Research-only model instructions supplement these checks; none guarantees detection of every phrasing or language. Redirects point to **HDSA, HDBuzz, HDYO, and the user's neurologist or genetic counselor**. The tool is not suitable for personal care decisions.

### 2. Run the data and the papers yourself

The source and demonstration notebook are available for inspection. `notebooks/gemma4_hd_research.ipynb` first attempts to load attached Kaggle weights through a custom Transformers adapter. Only its fallback imports `src.llm`, using the configured Ollama or AI Studio backend. The Kaggle adapter uses a prompted JSON tool protocol, not the production backend's native tool-call transport.

The notebook generates two synthetic HD-style figures with matplotlib and sends them to `ask_vision`; it does not ingest real PMC papers or figures, or persist figure findings into the knowledge base. It imports the repository's tool registry and dispatcher for a simplified demonstration loop over available data. That is not production-chat parity. GPU execution, a complete fresh-session run and runtime have not been verified; there is no supported under-ten-minute claim.

The product's research-chat design lets researchers ask questions against indexed **Methods, Results, and Discussion sections** where full text is available. Its image-upload path is separate from the notebook's synthetic-figure demonstration. Neither a demonstration response nor a citation alone establishes that an answer is supported by the paper.

### 3. Generate new hypotheses

The `src/repurposing_scanner.py` agent walks 16 HD targets, asks Gemma 4 to nominate drug-repurposing candidates with rationales, scores them, and publishes the result to `data/experiment_*_results.json`. The autoresearch loop in `src/autoresearch.py` runs the same loop overnight on the Jetson — Karpathy-style, 100 runs better than 1 perfect plan. Five experiments have shipped so far (Experiments #1-#5), each with its own report on the live site, each flagged honestly with what worked and what didn't.

The chatbot exposes those hypotheses via `get_experiment_findings`. Anyone can ask "what's the top drug-repurposing hypothesis and which target?" and Gemma 4 picks the tool, fetches the answer, and disclaims it as an unvalidated computational idea.

### 4. Scout new data automatically

Every 24 hours, GitHub Actions runs `src/data_fetcher.py` (PubMed E-utilities, ClinicalTrials.gov REST v2, HDBuzz RSS, Open Targets GraphQL — all free public APIs) and writes fresh papers, trials, news, and target rankings into `data/`. The Jetson-side `src/agents/paper_scout.py` ingests new full-text from PubMed Central into the knowledge base. The pipeline is live in production and has been refreshing the data daily for weeks; figure-derived KB chunks (spec 2a) are wired up but the first production pass hasn't run yet, so the current chatbot answers from full-text chunks and the live data feeds. The chatbot gets sharper as the corpus grows.

## How Gemma 4 powers each pillar

| Pillar | Gemma 4 capability used |
|---|---|
| Understand & navigate | Native function calling (5 tools) + Sarvam translation + text/image medical guardrail |
| Run the data | Custom Kaggle Transformers adapter, with `src.llm` fallback; synthetic-figure prompts; simplified loop importing the repository tools. GPU execution unverified. |
| Generate hypotheses | Edge inference on Jetson AGX Orin (Ollama `gemma4:latest`) for the daily repurposing scanner + experiments |
| Scout new data | Edge inference on Jetson for full-text paper analysis and hypothesis refinement on each ingestion |

### The five tools the agentic chatbot picks from

- `search_papers(query)` — semantic + keyword search over the full-text knowledge base
- `get_clinical_trials(status?)` — live HD trials from ClinicalTrials.gov
- `get_target_info(gene)` — ranked HD targets table
- `get_experiment_findings(n?)` — AI-generated drug-repurposing hypotheses
- `get_latest_papers(days?)` — recently ingested corpus papers

User question → Gemma 4 emits a tool call → we execute → results feed back → up to three turns → Gemma 4 composes the cited answer. The UI surfaces which tools Gemma called for transparency.

## Architecture

```
       +-------------------+        +-----------------------+
       |   Jetson AGX Orin |        |  Google Cloud Run     |
       |  Ollama gemma4    |        |  api/chat.py +        |
       |  HD_LLM_BACKEND=  |        |  static site          |
       |  ollama           |        |  HD_LLM_BACKEND=      |
       |                   |        |  aistudio             |
       +---------+---------+        +-----------+-----------+
                 |                              |
                 v                              v
       +---------------------+        +-----------------------+
       | Daily agents:       |        |  Google AI Studio /   |
       | paper_scout         |        |  Gemini API           |
       | paper_analyzer      |        |  gemma-4-26b-a4b-it   |
       | repurposing_scanner |        +-----------+-----------+
       | hypothesis_refiner  |                    |
       | target_tracker      |                    |
       +---------+-----------+                    |
                 v                                v
       +---------------------------------------------------+
       |   Knowledge Base  (data/*.json + Upstash Vector)  |
       |   Full-text chunks, hypotheses, targets, trials   |
       +-----------------------------+---------------------+
                                     |
                                     v
                       +--------------------------+
                       |   User browser           |
                       |   chat.html + dashboard  |
                       |   22 Indian languages    |
                       +--------------------------+

  Demo notebook: notebooks/gemma4_hd_research.ipynb
                 custom Kaggle adapter; src.llm fallback
                 GPU execution unverified

  Backup mirror: same code also runs on Vercel serverless at
                 hd-research-agent.vercel.app
```

The historical application architecture used `src/llm.py`, switched by `HD_LLM_BACKEND` (`ollama` for the edge pipeline, `aistudio` for the hosted chatbot). The notebook's attached-weight path instead defines its own `ask`, `ask_vision` and `ask_with_tools` adapters; it imports `src.llm` only if attached-weight loading fails. Matching entry-point names do not establish equivalent inference or chat behavior.

## Why this wins the Health & Sciences track

| Track criterion | What this submission delivers |
|---|---|
| **Bridges humans and data** | One URL serves four kinds of user — patient, caregiver, researcher, data scientist — against the same knowledge base. Multilingual (22 Indian languages + English). |
| **Accelerates discovery** | Daily autonomous pipeline ingests new papers, runs Gemma 4 analyses, refines hypotheses. Five experiments shipped end-to-end, transparently rated. |
| **Democratizes knowledge** | Public source and a notebook demonstration intended for inspection and experimentation. GPU execution remains unverified. The product aims to provide source-linked research answers and redirect personal medical questions to appropriate support. |
| **Open lane** | Only Huntington's Disease entry in the competition. Only research-acceleration platform in a field of end-user assistants. |
| **Native Gemma 4 features used** | Multimodal vision (figure interpretation + image guardrail), native function calling (5 tools), edge inference on a Jetson AGX Orin, runs on hosted AI Studio for the live serverless chatbot. |
| **Safety stance** | English personal-decision routing, image screening and research-only model instructions. These are limited safeguards, not clinical validation or a comprehensive safety guarantee. |

## The moat: chat with the actual research

Most HD resources show titles, abstracts, or journalist summaries. We pull full-text papers from PubMed Central, chunk them by section, and let Gemma 4 + the five tools answer against the actual Methods, Results, and Discussion text. Every pipeline run adds chunks. Every experiment adds hypotheses. The chatbot gets sharper as the corpus grows.

## Submission-period observations

These are historical application observations, not results established by executing the notebook. Its checked-in code cells have no saved execution outputs.

- The agentic loop reliably picks the right tool: trial questions go to `get_clinical_trials`, target lookups to `get_target_info`, research questions to `search_papers`. Gemma 4 chains tools when needed.
- Multimodal vision works on both backends with the same `ask_vision()` call site — Ollama on Jetson, AI Studio for the live site.
- The medical-advice guardrail catches text patterns *and* uploaded personal medical images. Gemma 4 is the classifier for the image side.
- The daily pipeline already runs in production via GitHub Actions and has been refreshing the knowledge base every 24 hours for weeks.
- The Sarvam AI translation wrapper survived the rewrite unchanged — Gemma 4 sees English, the user gets their language back.
- Notebook inspection confirms two synthetic-figure prompts, imported repository tools and a five-question first-tool selection check. It does not establish successful GPU execution, complete fresh-session execution, timing, answer quality or production-chat parity.

## What did not ship (and why)

Cut from scope, in order:

- **Molecular structure reading for the repurposing scanner (spec 2c).** Gemma 4 reading 2D chemical structures reliably is unproven in the time available. Better to write this up honestly than ship a half-broken feature.
- **Pipeline function calling (spec 3b).** The daily agents still use `ask_json()` for structured extraction. Native function calling would be more robust but it is invisible in a demo, so the chatbot won.
- **Cloudflare-tunnel "edge-only chatbot" (spec option A).** Vercel cannot reach a LAN IP, and we wanted the live site to actually run Gemma 4 in production for judges, not behind a fragile tunnel. The pipeline is genuinely edge; the live chatbot is honestly hosted.

## Not clinical, on purpose

HD Research Hub is a research-and-education tool with a hard medical-redirect guardrail. We are data scientists, not doctors. Every output disclaims. The system prompt refuses to give personal medical advice, recommend medications, predict prognosis, or interpret personal medical imagery. It redirects to HDSA, HDBuzz, HDYO, and the user's own neurologist or genetic counselor.

Other entries in the competition aim at clinical decision support. We deliberately stay one step back from the clinic. For a "for good" hackathon, the safer story is the truer one — and "democratize knowledge" means safely.

## Reproducibility

`notebooks/gemma4_hd_research.ipynb` is demonstration code, not a verified reproduction of the deployed chatbot or ingestion pipeline.

- **Setup:** the notebook locates a checkout under `/kaggle/working/hd-research-agent` or clones the repository. A clone requires network access and follows the repository's default branch rather than a pinned revision. Record the commit and dependency versions for any attempted run.
- **Attached weights:** the notebook searches `/kaggle/input` for candidate weights and attempts to load them with `AutoProcessor` and `AutoModelForImageTextToText`. That path uses a custom adapter and a prompted JSON tool-call protocol. Model access, compatible dependencies and adequate GPU memory are prerequisites, not verified outcomes.
- **Fallback:** if attached-weight loading fails, it imports `src.llm`. `HD_LLM_BACKEND` defaults to `ollama` unless already set; the selected backend needs a reachable inference service or, for AI Studio, credentials. It does not automatically prove that both fallback backends work.
- **Figures and data:** the two figures are synthetic, including their statistical annotations. They are not research evidence. The notebook reads available repository data through imported tools; it does not run PMC ingestion or write figure-derived KB chunks. Synthetic image creation alone does not make the whole notebook offline.
- **Chat scope:** `run_agent` is a compact notebook helper, not `api/chat.py::run_agentic`. Shared tools do not reproduce the production request handling, medical/image guardrails, translation, citation checks or UI. Do not treat its short system prompt as equivalent safety coverage.
- **Evaluation:** the five-question check compares the first selected tool with an expected name. It does not validate answer accuracy, citation support, clinical safety or production parity. No measured accuracy or runtime is reported here.

Offline parser and adapter regression command, from the repository root:

```bash
python3 -m unittest discover -s tests -p test_notebook_tool_protocol.py
```

This command targets tool-protocol parsing only; it is not a GPU or end-to-end notebook test. **GPU execution is unverified**, and there is no fresh-session completion or under-ten-minute guarantee. Retain actual outputs, backend identification, hardware, dependency versions and timings before making those claims. Repository/model licensing assertions remain unresolved in this document.

## Historical submission stack

The following records the submission's infrastructure narrative, not a current hosting or model-availability check. It is not a notebook execution specification.

- **Google Cloud Run** — containerized Python server hosting the live chatbot + static site (primary). Same Google network as AI Studio → ~36% faster than the Vercel mirror on agentic tool questions (27.9 s vs 43.6 s on the same prompt).
- **Vercel** — second deployment kept live as a backup mirror.
- **Google AI Studio / Gemini API** — `gemma-4-26b-a4b-it` for hosted Gemma 4 inference (MoE, high-throughput).
- **Ollama on Jetson AGX Orin** — `gemma4:latest` (8B Q4_K_M) for edge inference, same `src/llm.py` switched via `HD_LLM_BACKEND=ollama`.
- **Upstash Vector** — embeddings for `search_papers`.
- **Sarvam AI** — 22 Indian languages.
- **GitHub Actions** — daily pipeline at 08:00 UTC.
- **PubMed, ClinicalTrials.gov, HDBuzz, Open Targets** — all free public APIs.

Google-on-Google: Gemma 4 (model) → Google AI Studio (API) → Google Cloud Run (host). One company, one stack.

## Submission links

These were listed for the submission; endpoint availability and deployment identity have not been reverified here.

- Live demo: [hdresearch.xyz](https://hdresearch.xyz)
- Chatbot: [hdresearch.xyz/chat.html](https://hdresearch.xyz/chat.html)
- Cloud Run direct (latency-optimized): [hd-research-hub-29376102730.us-central1.run.app](https://hd-research-hub-29376102730.us-central1.run.app)
- GitHub: [github.com/jravinder/hd-research-agent](https://github.com/jravinder/hd-research-agent)
- Notebook: `notebooks/gemma4_hd_research.ipynb`
- Video: to be recorded via `scripts/record_demo.py` (Playwright walkthrough)
- Design spec: `docs/superpowers/specs/2026-05-14-gemma4-hackathon-design.md`
- Execution plan: `docs/superpowers/plans/2026-05-15-gemma4-hackathon.md`

---

*Gemma is a trademark of Google LLC. This project is AI-generated research analysis, not medical advice.*
