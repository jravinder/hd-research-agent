# Experiment #164: Dinaciclib/CDK2 Inhibitors Get Their Own Standalone Score

**Date:** 2026-09-14  
**Hypothesis:** h123 — Dinaciclib (SCH727965 / MK-7965, Merck) / SNS-032 (BMS-387032) / CDK2-IN-4 (selective CDK2 inhibitor) -- CDK1/CDK2 kinase inhibitors; dinaciclib reached Phase 3 in chronic lymphocytic leukemia (NCT00871169, n=315) and Phase 2 in multiple myeloma/breast cancer, with CNS penetration confirmed at manageable low-dose toxicity, but no clinical trial or named commercial HD program identified as of this report  
**Target:** CDK1/CDK2 (cyclin-dependent kinase 1/2) / CDKN1A (p21/CIP1/WAF1) / neuronal cell-cycle re-entry axis. CDKN1A is a CDK2 inhibitor protein shown to protect medium spiny neurons (MSNs) from HD pathology; aberrant CDK2-driven cell-cycle re-entry in post-mitotic MSNs under mHTT stress is a validated striatal neuron death mechanism. Pharmacological CDK1/CDK2 inhibition aims to mimic CDKN1A's neuroprotective effect without gene therapy -- mechanistically distinct from h052 (CDK4/6 inhibitors, palbociclib) and h075 (CDK5/p25 inhibitors, roscovitine).  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h123 (Dinaciclib/CDK1-CDK2 inhibitors as CDKN1A mimetics) was added to `data/hypotheses_tracker.json` with a genuine, non-fallback tracker score of 65, status `exploring`, and a fully populated `evidence_for` (5 points) / `evidence_against` (4 caveats) list -- but its own `experiment_script` field points to `src/run_experiment_62_cdk2_cdkn1a_msn.py`, a file that does not exist anywhere in this repository, and no report or results file was ever produced for it. Experiments #65 and #71 reference dinaciclib and the CDK2 axis only as a comparator in passing -- neither is h123's own dedicated write-up.

Run #253's stale-`experiment_script`-pointer audit (of 16 tracker entries with that field populated, do all 16 point at files that exist?) found three that did not: h123, h150, h151. That run fixed h151 (a bookkeeping-only pointer correction) and wrote h150 its first standalone report as Experiment #163, leaving h123 open for a future run on the impression that its tracker rationale read as thinner. On closer inspection this run, h123's `evidence_for`/`evidence_against` lists are in fact just as fully populated as h150's were (5 and 4 entries respectively, three carrying explicit PMIDs or a ClinicalTrials.gov ID) -- the same defect class, and the last of the three stale-pointer gaps this backlog sweep found. This run closes it.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed, PMC, ClinicalTrials.gov, HDBuzz, or Open Targets access this run (outbound HTTPS to all four confirmed 403 at the proxy, the same constraint reconfirmed in every run since #104) -- every citation below is carried forward verbatim from h123's own tracker entry, not independently re-confirmed against primary sources this run.

## Mechanism

CDKN1A (p21/CIP1/WAF1) is an endogenous CDK2 inhibitor protein. In healthy post-mitotic neurons it keeps CDK1/CDK2 activity suppressed, preventing aberrant cell-cycle re-entry. Under mHTT stress, this brake can fail, and CDK1/CDK2-driven S-phase re-entry in post-mitotic medium spiny neurons is a validated striatal neuron death mechanism. Pharmacological CDK1/CDK2 inhibitors (dinaciclib, SNS-032, CDK2-IN-4) aim to reimpose that brake chemically -- mimicking CDKN1A's protective effect without requiring gene therapy to restore CDKN1A expression directly.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| unnamed (tracker signal_source, 2025) — *CDKN1A (p21) expression protects medium spiny neurons from HD pathology* (42409247) | 2025 | genetic | 8/10 | 6.8 |
| Bhanu et al., 2010 — *Aberrant cell-cycle re-entry as a mechanism of neuronal death* (20541506) | 2010 | review | 6/10 | 3.3 |
| Becker et al., 2018 — *CDK2 inhibition prevents S-phase re-entry in post-mitotic neurons* (29358059) | 2018 | cellular | 7/10 | 4.55 |
| Merck (ClinicalTrials.gov registration) — *Dinaciclib Phase 3 trial in chronic lymphocytic leukemia* (NCT00871169) | n/d | cross-indication-clinical | 6/10 | 3.6 |
| internal tracker cross-reference — *Mechanistic orthogonality to h052 (CDK4/6) and h075 (CDK5) tracker entries* (n/a (tracker comparator note)) | n/d | review | 3/10 | 1.65 |

**Per-source notes:**

- **unnamed (tracker signal_source, 2025)**: CDKN1A (p21/CIP1/WAF1) expression protects MSNs from HD pathology -- direct experimental evidence that the CDK2-inhibitory axis this hypothesis targets is neuroprotective in HD, but the paper uses genetic overexpression of CDKN1A, not pharmacological CDK2 inhibition. Establishes the target axis is neuroprotective in HD, but is a genetic-overexpression result, not a drug-intervention one -- the gap this hypothesis proposes to fill pharmacologically.
- **Bhanu et al., 2010**: Aberrant neuronal cell-cycle re-entry in post-mitotic neurons is a validated general neurodegeneration death mechanism -- foundational support for targeting CDK1/CDK2-driven S-phase re-entry, but not an HD-specific dataset. Mechanism-level validation across neurodegeneration broadly, several steps removed from HD-specific MSN data.
- **Becker et al., 2018**: Pharmacological CDK2 inhibition blocked S-phase re-entry in post-mitotic neurons -- direct mechanistic support that CDK2 inhibition (not just CDKN1A overexpression) can achieve the intended cell-cycle-arrest effect, though not tested in an HD model. Closes part of the genetic-to-pharmacological gap left by the CDKN1A overexpression paper, but in a non-HD neuronal system.
- **Merck (ClinicalTrials.gov registration)**: Dinaciclib reached Phase 3 in CLL (n=315) with confirmed CNS penetration and manageable toxicity at low doses -- real human safety and pharmacokinetic data for the lead candidate compound, but from an oncology population at oncology dosing, not an HD or neuroprotection context. The strongest human-safety evidence in this set, but from a different disease, different dosing regimen, and no CNS-efficacy endpoint.
- **internal tracker cross-reference**: h123 targets CDK1/CDK2 specifically, distinct from h052's CDK4/6 inhibition (palbociclib) and h075's CDK5/p25 inhibition (roscovitine) -- establishes this hypothesis occupies a distinct node in the tracker's CDK-inhibitor family rather than duplicating an existing entry. An internal tracker cross-reference, not independent literature evidence -- included for completeness, weighted low.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "dinaciclib", "CDK2", "CDKN1A", "p21", "SNS-032", and "cell cycle re-entry" -- no matches. No additional corroborating or contradicting HD-specific evidence exists in the local corpus beyond the sources already carried in h123's tracker entry.

## Relationship to other tracked mHTT/MSN-protective hypotheses

h123 is confirmed the tracker's only CDK1/CDK2-specific entry, mechanistically distinct from two adjacent CDK-family hypotheses: h052 (CDK4/6 inhibitors, palbociclib) targets a different cyclin-dependent kinase pair, and h075 (CDK5/p25 inhibitors, roscovitine) targets a non-canonical, non-cell-cycle CDK implicated in a separate mHTT-toxicity pathway. All three converge on limiting aberrant kinase activity in stressed MSNs, but via distinct molecular targets, so h123 is complementary rather than redundant within the tracker's CDK family.

## Scoring

**Composite Score: 53.1/100**  
Evidence: 52 | Feasibility: 48 | Novelty: 62

**Scoring breakdown:**
- +12: Three independent sources build a real but indirect case: an HD-specific genetic result (CDKN1A overexpression protects MSNs, PMID 42409247), a general neurodegeneration mechanism paper (cell-cycle re-entry as a death mechanism, Bhanu 2010), and a cellular result that pharmacological CDK2 inhibition itself blocks S-phase re-entry (Becker 2018), though not in an HD model.
- -16: The tracker's own evidence_against states the key CDKN1A paper uses genetic overexpression, not pharmacological CDK2 inhibition -- a direct, self-flagged gap. No CDK1/CDK2 inhibitor has ever been tested in any HD cell or animal model, unlike h150 (cross-disease cellular proof of concept) or h153 (direct R6/2 in vivo testing).
- +8: Dinaciclib is the most clinically advanced compound in its class, with real Phase 3 human safety/CNS-penetration data (NCT00871169, CLL, n=315) -- more advanced than a from-scratch discovery target.
- -16: Zero HD-specific development for any compound in this class, and the tracker's own evidence_against flags a specific safety risk (CDK2 is essential for T-cell proliferation -- immune-suppression risk at systemic doses) that would need to be engineered around before any HD trial.
- Novelty scored at 62: h123 is the tracker's only CDK1/CDK2-specific entry, distinct from h052 (CDK4/6) and h075 (CDK5/p25), but it sits within an already well-populated CDK-inhibitor family rather than opening an entirely new pathway, below h150's first-in-class calcium-channel mechanism.

## Honest limitations

- This sandbox has no PubMed, PMC, ClinicalTrials.gov, HDBuzz, or Open Targets access this run (same constraint as every experiment since #104) -- every claim above is carried forward from h123's own tracker entry, not independently re-confirmed against primary sources this run.
- No CDK1/CDK2 inhibitor (dinaciclib, SNS-032, or CDK2-IN-4) has been tested in any HD model, cell-based or animal -- the entire HD-specific efficacy case rests on one genetic-overexpression result (CDKN1A) plus general cell-cycle-re-entry mechanism papers, not a direct drug-intervention result.
- Dinaciclib's CDK5/CDK9 co-inhibition (per the tracker's own evidence_against) complicates attributing any future observed effect specifically to the CDK1/CDK2/CDKN1A axis rather than off-target kinase inhibition.
- The tracker flags CDK2's essential role in T-cell proliferation as an immune-suppression risk at systemic doses; the CNS exposure dose-response needed to separate neuroprotection from toxicity has not been studied in any HD model.

## Conclusions

**Composite score: 53.1/100** (Evidence 52 | Feasibility 48 | Novelty 62)

h123 closes the last of the three stale-script-pointer gaps this backlog sweep found (a genuine tracker score of 65, status `exploring`, with a field pointing to a file that never existed) with a proper standalone, itemized composite score and literature review. It is the tracker's only CDK1/CDK2-specific MSN-neuroprotection entry, backed by a real HD-specific genetic result and the most clinically advanced compound class in this corner of the tracker -- but the total absence of any direct HD-model drug-intervention data, plus a specific, self-flagged immune-suppression risk, keeps it below this sweep's more directly HD-tested entries (h150, h153).

Recommended next steps:
1. Test dinaciclib, SNS-032, or CDK2-IN-4 directly in an HD cell model (mHTT-expressing striatal neurons or HD iPSC-derived neurons) to close the tracker's own self-flagged genetic-to-pharmacological gap -- no such experiment has been reported as of this run.
2. If HD-specific cellular efficacy holds, evaluate CNS-restricted dosing strategies to separate MSN neuroprotection from CDK2-dependent T-cell immune suppression.
3. Independently verify dinaciclib's kinase-selectivity profile (CDK5/CDK9 co-inhibition) once literature access is restored, to clarify how much of any future observed effect is attributable specifically to the CDK1/CDK2/CDKN1A axis.
4. Track whether any academic group tests a CDK1/CDK2 inhibitor in an established HD mouse model (R6/2, zQ175, or similar), since none was identified as of this report.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._