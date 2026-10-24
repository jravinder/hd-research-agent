# HD Research Hub

Explore Huntington's disease papers, inspect saved source passages, and ask research questions with cited context. Browse trials, news, analyses and design concepts separately.

[Website](https://hdresearch.xyz/) · [Research chat](https://hdresearch.xyz/chat.html) · [Methodology and limitations](docs/METHODOLOGY_LIMITATIONS.md) · [Reproduction guide](docs/REPRODUCE_EXPERIMENT_1.md)

An open research-and-education platform for Huntington's Disease. One URL serves four kinds of person — patient, caregiver, researcher, curious learner — against the same knowledge base. Research answers use retrieved sources; when evidence is unavailable, the assistant falls back rather than presenting unsupported research prose. Personal-decision safeguards aim to redirect users to HDSA / HDBuzz / HDYO / a neurologist, but do not make the tool suitable for care decisions.

**Live site:** [hdresearch.xyz](https://hdresearch.xyz) (Vercel-fronted)
**Chatbot:** [hdresearch.xyz/chat.html](https://hdresearch.xyz/chat.html) uses saved paper passages and research tools. A citation identifies the source; it does not by itself verify that the answer accurately represents it.

> This project is for research and education. AI-generated hypotheses here are triage artifacts, not medical advice or validated findings. For medical information about HD, please visit [HDSA](https://hdsa.org), [HDBuzz](https://en.hdbuzz.net), [HDYO](https://hdyo.org), or your healthcare provider.

## Research Workflow

1. **Inspect papers and passages.** Coverage labels distinguish saved full text, abstracts, and discovery-only records. Full-text availability and ingestion are not guaranteed for every paper.
2. **Ask a research question.** Chat retrieves source context and exposes citations. English personal-decision rules and image screening are safeguards, not comprehensive clinical safety guarantees.
3. **Review analyses.** Saved reports include model-generated hypotheses and limitations. Model scores are uncalibrated judgments, not probabilities of efficacy. Overlapping inputs and inherited prompts limit independence between runs.
4. **Inspect trial matches.** Saved ClinicalTrials.gov searches provide registry context for candidates. A match is not clinical validation of a hypothesis, evidence of benefit, or a complete inventory of trials.
5. **Reproduce a bounded example.** The Experiment 1 guide documents model prerequisites and isolated outputs. A one-paper run with an installed Gemma model passed from clean source and a fresh Python environment; [the receipt](docs/evidence/reproduction-360/README.md) records its limits. Historical Llama parity and fresh Kaggle GPU execution remain unverified. The notebook is a demonstration, not production-chat parity.

## Data and Research Jobs

| Component | What it does | Execution |
|---|---|---|
| `paper_scout` | Discovers PubMed metadata and abstracts | Daily workflow, discovery-only |
| `knowledge_base` | Fetches accessible PMC text and saves section passages | Bounded daily batch |
| `preprint_scout` | Fetches preprint records | Daily workflow, best effort |
| `data_fetcher` | Refreshes papers, trials, news and target associations | Daily workflow |
| `hypothesis_refiner` | Reviews and rescores model-generated hypotheses | Attempted only when a model backend is available |
| `paper_analyzer`, `target_tracker`, `social_watcher`, `digest_writer`, `wiki_compiler` | Additional research scripts | Not scheduled by the repository's daily workflow |
| `autoresearch` | Repeated paper analysis and hypothesis generation | Explicit run; requires a model backend |

The workflow is configured for 08:00 UTC; a schedule is not proof of successful execution. Refreshes pass through a PR and exact-head checks. The homepage reports saved source and indexing status separately. See [historical hackathon notes](docs/HACKATHON.md) for the original submission narrative, not current deployment guarantees.

## Chat features

- **Native function calling.** Gemma 4 picks from 5 tools — `search_papers`, `get_clinical_trials`, `get_target_info`, `get_experiment_findings`, `get_latest_papers` — and composes a cited answer. Tool calls are surfaced in the UI.
- **Multimodal vision.** Upload a paper figure for model interpretation. Image screening attempts to reject personal medical images first; classification and figure interpretation can be wrong.
- **Persona aware.** A global `Learner · Patient · Researcher` switcher in the nav (stored in `localStorage`) changes the chat greeting, suggestions and model style instructions.
- **Translation.** The Sarvam AI integration offers 22 Indian languages. Translation and per-language answer quality have not been comprehensively validated.
- **Request status.** An elapsed timer shows how long the request has been pending. It does not measure model progress or identify a backend operation.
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
└── gemma4_hd_research.ipynb    # Demonstration notebook; GPU execution unverified
```

## Stack

- **Python 3.10+**
- **Google Gemma 4** across two backends, one codebase
  - **Edge:** Ollama on Jetson AGX Orin (`gemma4:latest`, 8B Q4_K_M) for the daily research pipeline
  - **Hosted:** Google AI Studio / Gemini API (`gemma-4-26b-a4b-it`, MoE high-throughput) for the live serverless chatbot
  - Selected at runtime via `HD_LLM_BACKEND=ollama|aistudio`. One module, two homes.
- **Google Cloud Run** — optional container deployment; historical timing is not a current latency benchmark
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
