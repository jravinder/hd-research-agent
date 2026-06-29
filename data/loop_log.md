# HD Research Agent — Autonomous Loop Log

Each entry is one 6-hour run of the autonomous research agent.

---

## 2026-06-29 00:00 UTC — Run #1

**Branch:** auto/improve-20260629-000241
**Status:** New PR opened

### What was found
Scanned all 20 papers in data/data.json (last fetched 2026-06-28). Two papers not yet in
hypotheses_tracker.json provided genuinely new signals:

1. **PMID 42322611** — "Mutant huntingtin disrupts TET1 transcription and alters DNA methylation
   in a Huntington's disease knock-in pig model."
   - TET1 decreases *before symptom onset* in HD pigs — a pre-symptomatic epigenetic window.
   - mHTT disrupts TBP binding to the TET1 promoter, causing 5mC/5hmC imbalance and silencing
     of neural genes.
   - Drug candidates: ascorbate (TET cofactor), decitabine (DNMT inhibitor).

2. **PMID 42231151** — "Phosphoproteomic profiling reveals post-translational dysregulation in
   Huntington's disease patient-derived neurons."
   - First HD phosphoproteomics in patient-derived neurons.
   - MXRA8 identified as a novel dysregulated node.
   - Suggests kinase inhibitor repurposing screen against HD PTM signature.

### What was done
- Added **h017** (TET1 activators / DNMT inhibitors) to data/hypotheses_tracker.json [score: 78]
- Added **h018** (HD-specific kinase inhibitors / MXRA8 pathway) to data/hypotheses_tracker.json [score: 68]
- Created **src/run_experiment_8_epigenetic_tet1.py** — full pipeline for Experiment #8:
  TET1 epigenetic intervention + PTM-kinase integration study.
- Created this loop_log.md.

### Already tracked (skipped)
anle138b, UCHL3/Tcid, lipid modulators, CYP46A1/efavirenz, Msh3 CRISPR, HTT1a ASO,
axonal transport restorers, ECM-targeting agents (all from experiments 6 & 7).

### Notes
- External API access blocked in cloud environment (PubMed, ClinicalTrials.gov, HDBuzz, Open Targets
  all returning 403 via proxy). data.json from 2026-06-28 restored from git after data_fetcher.py
  overwrote it with empty results.
- Next run: check for new papers once API access is available; consider running Experiment #8
  on Jetson AGX Orin (Ollama available there).

---
