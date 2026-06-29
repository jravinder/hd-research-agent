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

## 2026-06-29 06:00 UTC — Run #2

**Branch:** auto/improve-20260629-060314
**Status:** New PR opened

### What was found
Scanned all 20 papers in data/data.json (last fetched 2026-06-28). Two papers not yet in
hypotheses_tracker.json provided genuinely new signals:

1. **PMID 42031349** — "Propagation of gut-injected AAV2/1-Htt171-82Q to the brain induces
   Huntington's disease-like pathology."
   - **First direct experimental evidence** that mHTT can propagate from the gut to the brain
     via the vagal/enteric route in mice, inducing HD-like brain pathology.
   - Opens a peripheral-to-central intervention window: gut-targeted drugs that block mHTT
     seeding before it reaches the CNS.
   - Drug candidates: **rifaximin** (gut-specific antibiotic, FDA-approved for hepatic
     encephalopathy — another gut-brain axis disease), **sodium butyrate** (HDAC inhibitor
     from gut microbiome, crosses BBB, neuroprotective in HD mouse models), probiotics.
   - PD gut-brain axis (Braak hypothesis) is the well-established analogue — now emerging for HD.

2. **PMID 42209021** — "Striatal Neuron Excitability Is Regulated by Huntingtin in the Adult Brain."
   - HTT **loss-of-function** (haploinsufficiency of wild-type HTT) directly reduces SPN
     excitability in the adult mouse brain — first in vivo demonstration.
   - SPNs are the most vulnerable neurons in HD; excitability loss may precede degeneration.
   - Drug candidates: **AMPA PAMs** (ampakines — restore SPN depolarization), **KATP channel
     openers** (diazoxide, levcromakalim — modulate SPN hyperpolarization threshold).

### What was done
- Added **h019** (gut-brain axis / rifaximin / sodium butyrate) to data/hypotheses_tracker.json [score: 71]
- Added **h020** (SPN excitability modulators / AMPA PAMs / KATP openers) to data/hypotheses_tracker.json [score: 66]
- Created **src/run_experiment_9_gut_brain_axis.py** — full pipeline for Experiment #9:
  gut-brain axis mHTT propagation + SPN excitability study. Ready to run on Jetson AGX Orin.
- Added EXP-008 and EXP-009 entries to src/build_site.py experiments list so they appear in
  the site once reports are generated.

### Already tracked (skipped)
anle138b, UCHL3/Tcid, lipid modulators, CYP46A1/efavirenz, Msh3 CRISPR, HTT1a ASO,
axonal transport restorers, ECM-targeting agents (h009-h016), TET1/DNMT inhibitors (h017),
MXRA8 kinase inhibitors (h018).

### Also scanned (not new enough for a hypothesis)
- PMID 41850723 (HTT interactome / DNA repair) — DNA damage in HD somewhat previously tracked.
- PMID 42162688 (systematic review of pharmacotherapies) — review paper; cholinergic modulators
  are standard of care for cognitive decline, not novel enough.
- PMID 41937711 (pallidal DBS oscillations) — DBS optimization, not a drug repurposing angle.

### Notes
- External API access still blocked in cloud environment. Working from data.json (2026-06-28).
- Next run: check if fresh papers are available via PubMed. If data.json is still from Jun 28,
  nearly all 20 papers in the current corpus have now been mined for hypotheses.
  Consider running data_fetcher.py once API proxy opens to get the next batch of papers.
- To run Experiment #9 on Jetson: `cd src && python3 run_experiment_9_gut_brain_axis.py`

---
