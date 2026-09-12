# Experiment #15: AMT-130 Gene Therapy — Evidence, Feasibility, Novelty

**Date:** 2026-09-12
**Method:** rule-based rubric applied to the h033 evidence dossier (no LLM, no live network call)
**Hypothesis:** h033 — AMT-130 (uniQure AAV5-miHTT gene therapy)

## Research Question

AMT-130 is the furthest along of any candidate in this tracker — uniQure has filed a Biologics License Application with the FDA, making it the first potential gene therapy approval for Huntington's disease. Does that regulatory progress hold up as evenly strong across evidence, feasibility, and novelty individually, or is it carried mainly by one dimension?

## Why This Uses a Rubric, Not an LLM Call

This project's cloud automation runner only has outbound access to GitHub — a local Ollama/Gemma 4 instance and live PubMed E-utilities are both unreachable from here. Following the same fix used for Experiment #12 (kynurenine pathway) and Experiment #13 (complement cascade), this experiment scores h033's existing, previously-curated evidence dossier against an explicit, itemized rubric instead — fully reproducible, no external dependency.

## Pathway Biology

AMT-130 is an AAV5 vector carrying an engineered microRNA (miHTT) that is injected directly into striatal and cortical tissue, where it is taken up by post-mitotic neurons and expressed indefinitely. The miHTT is processed by the cell's own RNAi machinery (RISC) to silence total HTT mRNA — both mutant and wild-type — catalytically, so a single molecule of miHTT can direct degradation of many HTT transcripts over time. Because AAV5 does not integrate into a rapidly-dividing cell population in the adult CNS, the effect is expected to persist for the life of the transduced neuron from one injection.

## Rubric Scoring

### Evidence — 50/100 (weight 0.4)

- [x] +28: NCT05243017 human Phase 1/2 trial (14 patients) generated 18-month in-human safety and HTT-lowering biomarker data — direct clinical proof-of-mechanism, not just preclinical
- [x] +20: FDA agreed the existing Phase 1/2 data package can serve as the basis for a Biologics License Application — the only hypothesis in this tracker with this level of independent regulatory validation
- [x] +14: AAV5 CNS delivery mechanism separately de-risked by prior human gene therapy programs in Parkinson's (AAV2-AADC), Batten disease (AAV9-CLN6), and SMA (AAV9-SMN1)
- [x] +10: Catalytic RISC-mediated miRNA silencing achieves sustained target knockdown from a single dose, mechanistically deeper than stoichiometric ASO binding
- [x] -14: Disclosed data emphasizes an HTT-lowering biomarker and safety readout, not yet a published motor or cognitive clinical-efficacy endpoint — a biomarker change is not the same as proven clinical benefit
- [x] -8: Single Phase 1/2 cohort of 14 patients with no confirmatory Phase 3 trial yet; BLA acceptance for review does not by itself guarantee approval

### Feasibility — 24/100 (weight 0.35)

- [x] +24: One-time administration removes the lifelong adherence burden of repeat intrathecal ASO dosing that competing programs (tominersen/h032) require
- [x] +18: 18 months of in-human safety follow-up already generated for this exact delivery route and dose regimen now under FDA review, not just a theoretical delivery plan
- [x] +14: FDA's willingness to review a BLA on the current data package is itself a feasibility signal, not only a scientific one
- [x] -10: Non-allele-selective silencing suppresses wild-type HTT alongside mutant HTT; wild-type HTT has essential roles in vesicle transport, BDNF signaling, and neuronal survival
- [x] -9: Effect is not reversible or re-dosable if a delayed adverse effect emerges, unlike ASOs that clear from the body within months
- [x] -8: Delivery requires bilateral stereotactic neurosurgery into the striatum, a materially more invasive procedure than a lumbar intrathecal injection
- [x] -5: Pre-existing AAV5 immunity in some patients reduces transduction efficiency and narrows the eligible patient population

### Novelty — 22/100 (weight 0.25)

- [x] +25: Only tracked hypothesis that is a one-time, durable AAV-delivered gene therapy already filed for regulatory approval — the most clinically advanced status of any of the 83 tracker entries
- [x] +14: Catalytic RNAi/miRNA silencing is mechanistically distinct from the ASO-based HTT-lowering programs already tracked (h014, h026, h032, h056)
- [x] +8: Persists independent of ongoing patient adherence, unlike every pharmacological or repeat-dosed entry in the tracker
- [x] -15: Non-allele-selective total-HTT lowering is not itself a new strategy — h032 (tominersen) and h056 (ALN-HTT02) already pursue total-HTT lowering via different modalities
- [x] -10: AAV-mediated CNS gene therapy as a delivery platform is not novel outside HD — already used in Parkinson's, Batten disease, and SMA

### Composite: 33.9/100

The tracker's existing h033 score is 80/100 — this rubric, built independently from the same underlying evidence, scores it 46.1 points lower. That gap is the finding, not an error to paper over (see Key Finding).

## Key Finding

AMT-130's evidence pillar (50/100) is the strongest basis any hypothesis in this tracker can currently claim: real human safety and biomarker data, and an FDA regulatory review already underway. But the feasibility pillar collapses once the same dossier's own evidence_against items are itemized (24/100) — non-allele-selective knockdown of essential wild-type HTT, no ability to re-dose or reverse the intervention if a delayed problem emerges, and invasive bilateral neurosurgery all land as real, weighty costs rather than footnotes. The tracker's score of 80 reads as anchored on regulatory and clinical-stage progress; this rubric agrees that progress is genuinely the best in the tracker, but treats the irreversibility and non-selectivity of a one-time AAV gene therapy as a materially larger feasibility discount than the tracker score alone conveys. Being the most clinically advanced candidate and being the least forgiving of a mistake are both true here at once.

## What Would Change This Score

- Publication of a motor or cognitive clinical-efficacy endpoint from the European Phase 1/2 cohort, not just the HTT-lowering biomarker and safety data available today
- Any published long-term (multi-year) follow-up showing wild-type HTT loss-of-function is well tolerated in this specific dosing regimen
- FDA's actual approval decision on the BLA, which would be a stronger feasibility signal than FDA merely agreeing to review it

## Note for the Tracker

This experiment does not overwrite h033's tracker score — `data/hypotheses_tracker.json` is append-only per its own `scores` history convention, and reconciling a rubric-vs-curator disagreement is a judgment call for a future run, not this one. It's recorded here so the gap is visible rather than quietly inconsistent between the tracker and this report.

## Limitations

- This is a rubric applied to a single hypothesis's existing evidence entries, not a fresh literature search — it cannot surface papers or trial updates not already in the tracker.
- Point values in each rubric item are a documented judgment call, not derived by any statistical or learned process; a different reviewer could reasonably weight them differently.
- No live PubMed, ClinicalTrials.gov, or Ollama access was available in this run's environment; this script does not attempt either.
- We are data scientists, not doctors or regulatory reviewers — this rubric is an educational triage exercise, not an assessment of whether AMT-130 should be approved.

## Reproducibility

Run with: `python3 src/run_experiment_15_amt130_genetherapy.py`
No external dependencies beyond the Python standard library and `data/hypotheses_tracker.json`.
Raw results: `data/experiment_015_amt130_genetherapy_results.json`

*Educational, not clinical or medical advice. AI-research-assisted hypothesis scoring only — we are data scientists, not doctors.*
