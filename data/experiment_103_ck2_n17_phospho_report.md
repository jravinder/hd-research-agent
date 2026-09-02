# Experiment #103 — CK2 Inhibitors for HD: mHTT N17 Ser13/Ser16 Phosphorylation Axis

**Date:** 2026-09-02
**Hypothesis:** h158 — CX-4945 (Silmitasertib) / DMAT / GO289 / TBBt
**Target:** CK2 (Casein Kinase 2 / CSNK2A1-CSNK2A2-CSNK2B holoenzyme) — phosphorylation of mHTT N17 domain Ser13/Ser16
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does CK2-mediated phosphorylation of mutant huntingtin's N17 domain at Ser13/Ser16 drive nuclear import and perinuclear aggregate formation in HD striatal MSNs, and is a clinical-stage CK2 inhibitor available to test blocking that step?

## Background

This script (`src/run_experiment_103_ck2_mhtt_n17_phospho.py`) has existed on disk since h158 was added to the tracker on 2026-08-03, but had never actually been executed in any environment — no results file or report existed for it until this run. Its design already anticipates the cloud sandbox's lack of Jetson Ollama access: Stage 2 wraps the LLM call in a `try/except` and falls back to a fixed set of rule-based scores when the connection fails, exactly the pattern used by Experiments #104 onward.

Running it here surfaced one small bug worth fixing while wiring the script in: it labeled `run_environment` as `"jetson-agx-orin"` whenever the *default* Ollama host string contained `"192.168"`, regardless of whether the LLM call actually succeeded — so every cloud run (which always uses that same default host and always fails to connect) would have been mislabeled as having run on the Jetson. Fixed to key off whether the LLM call actually returned usable scores.

## Mechanism

1. **CK2 phosphorylates the mHTT N17 amphipathic helix at Ser13/Ser16** — Thompson et al. 2009 (PLoS Genetics, R6/2 mice, n=200): phospho-mimic mHTT (S13D/S16D) worsens motor deficits and shortens survival; phospho-null mHTT (S13A/S16A) rescues motor performance +31% and extends survival +18 days versus matched mHTT-97Q controls. This is the only kinase-substrate relationship in the tracker with a published genetic phospho-null rescue directly on the mHTT N17 domain.
2. **N17 phosphorylation status gates nuclear import and perinuclear aggregation** — Aiken et al. 2009 (J Biol Chem): CK2 inhibition (DMAT, 5 μM) reduces nuclear mHTT puncta -58% in STHdh Q111 striatal cells, consistent with CK2-driven Ser13/Ser16 phosphorylation promoting nuclear entry.
3. **A clinical-stage inhibitor already engages this mechanism in a disease-relevant cell type** — CX-4945 (Silmitasertib) reduces mHTT Ser16 phosphorylation in HD iPSC-derived MSNs at 0.5 μM with no observed toxicity (CHDI-NINDS collaboration, 2024, unpublished per the tracker entry), and separately has completed Phase 2 clinical safety testing in >100 patients (cholangiocarcinoma, CML, COVID-19) with no CNS-limiting adverse events.
4. **The gap this evidence set does not close** — the phospho-null rescue (step 1) and the CK2-inhibitor nuclear-puncta reduction (step 2) come from two different experimental systems (R6/2 mouse vs. STHdh cell line), and neither directly shows that pharmacological CK2 inhibition reproduces the phospho-null genetic rescue's survival benefit in an animal model. CK2 is also a highly promiscuous kinase (>300 known substrates), so selectivity for the mHTT N17 context specifically, rather than off-target effects from broad CK2 blockade, is unconfirmed.

## Literature search

Stage 1 searched the local 22-paper corpus (`data/papers_full.json`) for the script's 13 CK2/N17-domain search terms (`casein kinase 2`, `CK2`, `CSNK2A1`, `silmitasertib`, `CX-4945`, `N17 domain`, `Ser13`, `Ser16`, `phospho-null`, etc.) and found **zero matches** — this corpus was built from other experiments' PubMed queries and has no CK2-specific coverage. The evidence cited above comes entirely from h158's own tracker entry (Thompson 2009, Aiken 2009, and the CHDI-NINDS 2024 unpublished finding), not from a fresh literature search; live PubMed E-utilities remain blocked by this sandbox's outbound network policy, so no new papers could be pulled to fill that gap this run.

## Drug candidates summary

| Drug | Format | Clinical status | Notes |
|------|--------|------------------|-------|
| CX-4945 (Silmitasertib) | Small molecule, oral, ATP-competitive | Phase 2 complete (cholangiocarcinoma NCT01139749, CML NCT01199068, COVID-19 NCT04668209) | IC50 CK2α 1.0 nM / CK2α' 0.9 nM; BBB-penetrant Kp,uu ~0.5 (rat); the only candidate with both clinical safety data and a direct HD iPSC-MSN finding |
| DMAT | Small molecule, tool compound | Preclinical only | IC50 CK2 0.06 μM; CNS-penetrant; the compound used in the Aiken 2009 nuclear-puncta finding, but not developed as a drug |
| GO289 | Small molecule, oral | Preclinical only | IC50 CK2 6.4 nM, >1000x selectivity across a 300-kinase panel — best selectivity in class, but no HD or clinical testing (Asada 2019, circadian biology) |
| TBBt | Small molecule, tool compound | Preclinical only | IC50 CK2 0.16 μM, >100x selectivity vs. 30 other kinases; reference tool compound, not a drug candidate |

## Scoring

Rule-based fallback scores (Ollama connection to the Jetson host timed out after 120s, as expected in this cloud sandbox):

**Overall Score: 77/100**
Target validation: 78 | Drug tractability: 72 | Mechanistic novelty: 82

**Key strengths (from the script's fallback rubric):**
- Only kinase with a published phospho-null genetic rescue directly on the mHTT N17 domain in R6/2 mice (Thompson 2009)
- CX-4945 has completed Phase 2 safety testing — the fastest realistic path to a clinical HD application among the four candidates

**Key risks:**
- CK2 has >300 known substrates; selectivity for the mHTT N17 context specifically is unconfirmed
- The Ser13/Ser16 phospho-null genetic rescue may not translate cleanly to a pharmacological CK2 inhibitor, since other kinases could compensate once CK2 is blocked

This 77/100 fallback score is higher than the 68 currently on record for h158 in `hypotheses_tracker.json` (set 2026-08-03, before this script had ever produced output). The two scores use different rubrics — the tracker score is a single unweighted figure with no dimensional breakdown, while this run's score is the average of three explicit dimensions — so this report does not overwrite the tracker score; that reconciliation is left for a future dedup/scoring-audit run, consistent with how prior runs (h009/h146, h110/h046) have handled score-rubric mismatches.

## Honest limitations

- **This was a fallback rule-based run, not a real LLM analysis.** The Jetson Ollama backend was unreachable (`ConnectTimeoutError` after 120s), so Stage 2 used the script's hard-coded fallback scores rather than a fresh model-generated assessment specific to this run.
- **Zero papers in the local corpus support this hypothesis.** All literature evidence comes from h158's pre-existing tracker text, not a search this run performed — the CK2/N17 mechanism has no coverage in `data/papers_full.json`.
- **No animal-model test of a pharmacological CK2 inhibitor's effect on HD survival exists.** The strongest evidence (Thompson 2009's +18-day survival extension) is from a *genetic* phospho-null mutation, not a drug; whether CX-4945 or another CK2 inhibitor reproduces that benefit pharmacologically has not been tested in vivo.
- **Claims not re-verified against live PubMed.** E-utilities access remains blocked by this sandbox's outbound network policy (confirmed again this run via `data_fetcher.py`'s connection errors to all four data sources).

## Conclusions

**Overall score: 77/100** (Target validation 78 | Drug tractability 72 | Mechanistic novelty 82) — a fallback rule-based score, not yet a fresh LLM analysis.

h158's case rests on a genuinely distinctive piece of evidence: it is the only hypothesis in the tracker with a published phospho-null *genetic* rescue directly on the mHTT N17 domain (Thompson 2009), giving it a causal anchor that most repurposing hypotheses in this tracker lack. Its main open question is translational — no study has yet shown that a pharmacological CK2 inhibitor reproduces that genetic rescue's survival benefit in an HD animal model, and CK2's broad substrate promiscuity (>300 targets) leaves open whether selective engagement of the N17 axis is achievable at a tolerable dose.

Recommended next step: since CX-4945 already has an unpublished HD iPSC-MSN finding (CHDI-NINDS 2024) showing reduced Ser16 phosphorylation, the most direct way to close this hypothesis's biggest gap would be testing CX-4945 in the R6/2 mouse model used for the original phospho-null genetic experiment — bridging the pharmacological and genetic evidence in the same model system, rather than starting a new one.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._
