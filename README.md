# HD Research Hub

> **Gemma 4 Good Hackathon submission · Health & Sciences track ($10,000).** Agentic Huntington's Disease research assistant powered by **Google Gemma 4** (native function calling + multimodal vision + persona-aware). The only HD entry in the field. [Live demo](https://hdresearch.xyz/chat.html) · [Technical write-up](docs/HACKATHON.md) · [Notebook](notebooks/gemma4_hd_research.ipynb) · [Submission index](SUBMISSION.md)

An open research-and-education platform for Huntington's Disease. One URL serves four kinds of person — patient, caregiver, researcher, curious learner — against the same knowledge base. Research answers use retrieved sources; when evidence is unavailable, the assistant falls back rather than presenting unsupported research prose. Personal-decision safeguards aim to redirect users to HDSA / HDBuzz / HDYO / a neurologist, but do not make the tool suitable for care decisions.

**Live site:** [hdresearch.xyz](https://hdresearch.xyz) (Vercel-fronted)
**Chatbot:** [hdresearch.xyz/chat.html](https://hdresearch.xyz/chat.html) — chat with the actual research, upload paper figures, ask Gemma 4 anything about HD.
**Cloud Run direct (latency-optimized backing host):** [hd-research-hub-29376102730.us-central1.run.app](https://hd-research-hub-29376102730.us-central1.run.app)

> This project is for research and education. AI-generated hypotheses here are triage artifacts, not medical advice or validated findings. For medical information about HD, please visit [HDSA](https://hdsa.org), [HDBuzz](https://en.hdbuzz.net), [HDYO](https://hdyo.org), or your healthcare provider.

## Five ways the Hub helps people

1. **Understand the disease and navigate it.** Plain-language chatbot grounded in real PubMed papers. Available in English plus 22 Indian languages via Sarvam AI. Personal-decision routing and image screening supplement the model's research-only instructions; they are not comprehensive safety guarantees.
2. **Run the data and the papers yourself.** Reproducible Kaggle notebook + open repo. Anyone re-executes the full pipeline on a Kaggle GPU.
3. **Generate new hypotheses.** Autoresearch loop on a Jetson AGX Orin proposes and scores drug-repurposing candidates. Eight-plus experiments shipped, each with an honest writeup — building a unified HD cascade model (gut-brain → metabolic/NAD+ → lipid rafts → proteostasis → epigenetic).
4. **Ground every hypothesis in reality.** Each AI drug candidate is cross-referenced against live ClinicalTrials.gov data (`clinical_validation.json`), so readers can tell clinical momentum (e.g. metformin, nicotinamide riboside — both in real HD trials) from pure speculation.
5. **Scout new data automatically.** Daily GitHub Actions pipeline ingests PubMed, ClinicalTrials.gov, HDBuzz, Open Targets, and biorxiv + medrxiv preprints.

## What it does (autonomous agent stack)

| Agent | What it does | Cadence |
|---|---|---|
| `paper_scout` | Pulls new HD papers from PubMed, ingests full text from PMC | Daily |
| `paper_analyzer` | Reads each paper, extracts targets / compounds / findings | Daily |
| `hypothesis_refiner` | Reviews AI-generated drug-repurposing hypotheses, rescores | Weekly |
| `target_tracker` | Re-ranks 16 HD targets across Open Targets + paper mentions | Daily |
| `preprint_scout` | Indexes HD preprints from biorxiv + medrxiv (new) | Daily |
| `data_fetcher` | Trials + HDBuzz news refresh | Daily |
| `social_watcher` | Watches HD-research signals on social channels | Daily |
| `digest_writer` | Composes the daily digest | Daily |
| `wiki_compiler` | Refreshes the local research wiki | Weekly |
| `autoresearch` | Overnight loop: question → search → score → log | Manual / scheduled |

Activity is surfaced on the homepage as a live "Autonomous research agents" strip with real timestamps and the most recent item each agent produced.

## Chat features

- **Native function calling.** Gemma 4 picks from 5 tools — `search_papers`, `get_clinical_trials`, `get_target_info`, `get_experiment_findings`, `get_latest_papers` — and composes a cited answer. Tool calls are surfaced in the UI.
- **Multimodal vision.** Upload a paper figure and Gemma 4 reads it. A vision guardrail classifies the image first; personal medical images (MRI, brain scans, photos, genetic test reports) are refused and redirected.
- **Persona aware.** A global `Learner · Patient · Researcher` switcher in the nav (stored in `localStorage`) changes the chat greeting, the suggestion chips, and a style note appended to the Gemma 4 system prompt. The homepage topic explorer reads the same persona.
- **22 Indian languages.** Sarvam AI translates the user's question to English, Gemma 4 answers, the answer is translated back.
- **Progressive status.** While Gemma 4 is composing, the typing indicator shows the model name, an elapsed timer, and a rotating phase label (`Picking the right tool from the 5 available…` → `Searching the corpus and live data feeds…` → `Composing the answer with citations…`).
- **Research-only boundaries.** Explicit personal medication, testing, prognosis and result-interpretation requests are redirected by English intent rules before inference. General research questions and diagnosis context are not automatically refused. Image screening and model instructions provide additional checks. These rules do not cover every phrasing or language; the tool is not suitable for personal care decisions.

## Quick start

For a bounded rerun of the saved abstract-analysis experiment, see
[Experiment 1 reproduction](docs/REPRODUCE_EXPERIMENT_1.md). It documents the
Ollama prerequisite, preflight check and separate output directories.

```bash
pip install -r requirements.txt

# Pull fresh data from every source and rebuild the static site
python3 src/build_site.py --no-deploy --refresh-data

# Run the literature agent (pulls and analyzes PubMed papers)
python3 src/literature_agent.py

# Run the repurposing scanner (AI-generated drug hypotheses)
python3 src/repurposing_scanner.py

# Index HD preprints from biorxiv + medrxiv
python3 src/agents/preprint_scout.py --days 30

# Run the full autoresearch loop overnight
python3 src/autoresearch.py --hours=8
```

## Architecture

```
src/
├── data_fetcher.py             # PubMed, ClinicalTrials.gov, HDBuzz, Open Targets ingestion
├── build_site.py               # Generates index.html from live data, auto-deploys
├── literature_agent.py         # PubMed paper fetcher + LLM analyzer
├── repurposing_scanner.py      # Drug-target cross-reference + AI hypothesis generator
├── trial_tracker.py            # ClinicalTrials.gov HD pipeline monitor
├── autoresearch.py             # Autonomous overnight research loop
├── llm.py                      # Gemma 4 across two backends (Ollama edge + AI Studio hosted)
├── chat_tools.py               # 5 tools + schemas for the agentic chatbot
└── agents/
    ├── paper_scout.py          # New HD papers from PubMed
    ├── paper_analyzer.py       # Per-paper extraction
    ├── hypothesis_refiner.py   # Drug-repurposing review + rescoring
    ├── target_tracker.py       # Target ranking
    ├── preprint_scout.py       # biorxiv + medrxiv HD preprints (new)
    ├── social_watcher.py       # HD-research signals on social
    ├── digest_writer.py        # Daily digest composer
    └── wiki_compiler.py        # Research wiki refresh

api/
├── chat.py                     # Vercel + Cloud Run serverless chatbot — Gemma 4 agentic loop
└── translate.py                # Sarvam AI 22-language wrapper

notebooks/
└── gemma4_hd_research.ipynb    # Reproducible Kaggle notebook — runs the same src/llm.py
```

## Stack

- **Python 3.10+**
- **Google Gemma 4** across two backends, one codebase
  - **Edge:** Ollama on Jetson AGX Orin (`gemma4:latest`, 8B Q4_K_M) for the daily research pipeline
  - **Hosted:** Google AI Studio / Gemini API (`gemma-4-26b-a4b-it`, MoE high-throughput) for the live serverless chatbot
  - Selected at runtime via `HD_LLM_BACKEND=ollama|aistudio`. One module, two homes.
- **Google Cloud Run** — production container host for the live chatbot (faster path to AI Studio than Vercel, ~28s on agentic tool questions vs ~43s on Vercel)
- **Vercel** — fronts the `hdresearch.xyz` domain, serves the static site + serverless chatbot mirror
- **PubMed E-utilities** · **ClinicalTrials.gov** · **HDBuzz RSS** · **Open Targets GraphQL** · **biorxiv + medrxiv APIs** — all free, no auth
- **Upstash Vector** — embeddings for `search_papers`
- **Sarvam AI** — 22 Indian languages
- **GitHub Actions** — daily data refresh at 08:00 UTC
- **No litellm.** Removed for supply-chain reasons; direct `requests` to Ollama `/api/chat` and to the Gemini API `generateContent` endpoint.

## Data sources

All public, no auth:

- [PubMed](https://pubmed.ncbi.nlm.nih.gov/) — Research literature
- [ClinicalTrials.gov](https://clinicaltrials.gov/) — Active HD trials
- [HDBuzz](https://en.hdbuzz.net/) — HD news in plain language
- [Open Targets](https://platform.opentargets.org/) — Drug-target associations
- [biorxiv](https://www.biorxiv.org/) + [medrxiv](https://www.medrxiv.org/) — HD preprints
- [HDSA](https://hdsa.org/hd-research/therapies-in-pipeline/) — Therapy pipeline

## Resources for people affected by HD

This is a research tool. If you or someone you know is living with HD, the people below can actually help:

- [**HDSA**](https://hdsa.org) (1-800-345-HDSA) — Support groups, Centers of Excellence, social workers, advocacy
- [**HDBuzz**](https://en.hdbuzz.net) — Research news explained in plain language
- [**HDYO**](https://www.hdyo.org) — Resources for young people and young families
- [**Enroll-HD**](https://www.enroll-hd.org) — Join the world's largest HD natural history study
- [**HD Reach**](https://hdreach.org) — Rehab and exercise resources
- **A neurologist or genetic counselor** — for anything personal

## Contributing

All welcome — data scientists, ML engineers, bioinformaticians, HD researchers, families, and anyone who wants to help. Open an issue or submit a PR.

### Publishing Research

The [Research Workspace](https://hdresearch.xyz/research.html) reads the generated
`data/research_workspace.json`. Its source of truth is `data/experiments.json`,
also used by the homepage catalog, experiment count, activity and chat retrieval.
Publication status is separate from run state: a published report can describe a
partial analysis or an unbuilt design. A script alone is not a publication.

1. Add a registry entry for each report, including variants. Keep unfinished work
   `draft`. Record the question, method, summary, limitations and report date.
   Set `category` for every entry, including drafts: `analysis` for saved research
   analyses, `concept` for design studies, or `project_note` for access probes,
   repository investigations, failed-run audits and unexecuted plans. Category is
   independent of `run_state`; a completed note is not a completed analysis.
2. Review the report/results against the write-up. Record explicit SHA-256 values
   in `reviewed_sources`; changed artifacts require a fresh review, not automatic
   hash updates. Dedicated HTML pages are optional; report-only studies are supported.
3. Run `python3 src/build_site.py --no-deploy` to rebuild the workspace and homepage.
4. Run `python3 scripts/build_research_workspace.py --check` and
   `python3 scripts/prepare_vercel_static.py`. Missing artifacts, unregistered
   reports, stale review hashes, stale workspace data and stale homepage cards
   block publication. Submit the generated changes with the PR.

Workspace paper counts come from normalized PMIDs and distinct saved passages,
not the older cached KB statistics. Chat retains only bounded recent text in
memory; it does not retain uploaded images or treat earlier answers as evidence.
Hosted answers default to a 2,048-token output budget (`HD_MAX_OUTPUT_TOKENS`
overrides it). Incomplete or drafting-only output is not published as an answer;
the API returns `answer_status: source_fallback` with reviewed study context when
available. Failed image classification stops before interpretation.

### Passage Indexing

Discovery alone adds paper metadata, not Methods or Results. The daily refresh
discovers papers, attempts a bounded 20-paper PMC indexing batch (900-second
timeout), then generates the site. Valid cached passages survive source outages.
Partial success is published with explicit failure counts; total failure stops
publication. The status panel separates indexing attempts from content changes.

Run `python3 src/knowledge_base.py --max-papers 20` for a bounded local batch.
Omitting the limit requests a full refresh. `--data-dir PATH` isolates the corpus
and KB. This does not refresh the optional remote semantic index.

The opt-in `scripts/check_live_ingestion.py --live --pmid PMID --output-dir NEW_DIR`
checks actual PubMed discovery, PMC ingestion, and Methods/Results retrieval in
an empty directory, without model calls. See [verification scope and evidence](docs/evidence/ingestion-366/README.md).

## License

Apache 2.0. Gemma is a trademark of Google LLC.
