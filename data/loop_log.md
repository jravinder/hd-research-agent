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

## 2026-06-29 12:00 UTC — Run #3

**Branch:** auto/improve-20260629-120409
**Status:** New PR opened (1 open PR before this run: #148)

### What was found
Scanned data/data.json (last_updated 2026-06-29). Checked all papers and trials not yet
tracked. Found one high-confidence new signal not in h001-h018 (and not in PR #148's h019/h020):

**NAD+ depletion / mitochondrial dysfunction — Nicotinamide Riboside (NR)**

Three converging signals:
1. **PMID 42109206** — HD transgenic minipig iPSC model shows early mitochondrial/metabolic
   changes before symptom onset. First large-animal model evidence of pre-symptomatic metabolic
   drift.
2. **PMID 41850723** — HTT interactome analysis: HD neurons have impaired DSB (double-strand
   break) repair. Impaired DSB repair → PARP1 hyperactivation → NAD+ depletion (classic
   pathway validated in other neurodegeneration).
3. **NCT06853743** — "NAD-HD Study": Phase 2 RCT of Nicotinamide Riboside (NR) vs placebo
   in HD, 120 patients, Oslo University Hospital, recruiting since March 2025.

Connection to existing hypotheses: SIRT1 (activated by NR/NAD+) is known to activate TET
enzymes — creating a mechanistic link to the TET1 epigenetic axis (h017). These two pathways
converge.

### What was done
- Added **h021** (Nicotinamide Riboside / NR / NAD+ metabolism) to data/hypotheses_tracker.json
  [score: 76/100, status: in_trials]
- Created **src/run_experiment_10_nad_metabolic.py** — full pipeline for Experiment #10:
  7 targeted PubMed queries across NAD+/PARP1/SIRT1 in HD, mitochondrial dysfunction,
  NR/NMN in neurodegeneration, PARP inhibitors, HTT interactome, SIRT1-TET1 epigenetic
  convergence, and HD iPSC metabolic models. Ready to run on Jetson AGX Orin.
- Added **EXP-010** card to src/build_site.py (using EXP-010 to leave EXP-009 for PR #148)
- Rebuilt index.html (build_site.py --no-deploy ✅, check_site_links.py ✅)
- Updated loop_log.md

### Already tracked (skipped)
h001-h018 on main; h019 (gut-brain/rifaximin) and h020 (SPN/AMPA PAMs) in PR #148.

### Notes
- External API access still blocked in cloud. data.json from 2026-06-28 used as-is.
- Phase 2 trial (NCT06853743) is a strong clinical validation anchor for h021 — more
  clinically grounded than most of our existing hypotheses.
- SIRT1-TET1 convergence means h017 + h021 could be tested as a combination therapy
  (ascorbate + NR) — very low risk, both safe supplements.
- Next run: consider experiment #10 execution on Jetson; also investigate RG6496 (Roche
  Phase 1, NCT07246941) and SKY-0515 (Skyhawk Phase 2/3) for h022 and h023.

---
