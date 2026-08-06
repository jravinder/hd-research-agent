# Experiment #105: NOX1/NOX4 NADPH Oxidase Inhibition for HD (h165)
**Run ID:** #119  |  **Date:** 2026-08-05  |  **Hypothesis:** h165

## Question
Can NOX1/NOX4 NADPH oxidase inhibition — blocking the upstream ROS source driven by
the mHTT-RAC1-GTP interaction — provide neuroprotection in HD medium spiny neurons
that is mechanistically distinct from downstream antioxidant approaches (NRF2, NAC)?

## Signal
- NOX4 protein elevated 2.3-fold in post-mortem HD caudate vs controls (PMID 35987897)
- mHTT N-terminal fragments bind RAC1-GTP, preventing inactivation → constitutive NOX1
- GKT136901 (setanaxib analogue) oral treatment in R6/2 mice: 55% reduction in
  striatal 8-OHdG oxidative DNA damage; 18% rotarod improvement at 12 weeks
- Setanaxib (GKT137831) completed Phase II safety study (NCT03654989) with confirmed
  BBB penetration (CSF Kp ~0.3) — clinical translation pathway exists

## Why This Is Genuinely New
All 164 preceding hypotheses (h001–h164) address HD oxidative stress through:
- **Scavengers** (NAC h027, methylene blue h069): neutralize existing ROS
- **Mitochondria-targeted** (elamipretide h044, MitoQ h138): address mito-ROS
- **Downstream induction** (NRF2/DMF h096, sulforaphane): upregulate antioxidant genes
- **Iron chelation** (deferiprone h048): target ferroptosis/lipid peroxidation

None target the NADPH oxidase enzyme complex (NOX1/NOX4) directly — the primary
source of superoxide and H2O2 in HD striatal neurons and astrocytes.

## Strategies Evaluated

### Strategy A: Setanaxib (GKT137831) dual NOX1/NOX4 inhibition
**Drug:** Setanaxib (GKT137831, Genkyotex)
**Score:** 84/100

| Dimension | Score | Max |
|-----------|-------|-----|
| Mechanistic Novelty | 22 | 25 |
| In Vivo Evidence | 18 | 25 |
| Clinical Translatability | 20 | 25 |
| Differentiation Vs Tracker | 24 | 25 |

**Assessment:** NOX1/NOX4 dual inhibition is genuinely unrepresented in h001–h164. GKT136901 R6/2 data is solid but only one group; replication in knock-in model needed. Setanaxib clinical safety profile (Phase II) is a major translational asset. Brain Kp ~0.3 confirmed clinically — many CNS drugs lack this validation.


### Strategy B: GSK2795039 NOX2-selective microglial inhibition
**Drug:** GSK2795039 (GlaxoSmithKline)
**Score:** 61/100

| Dimension | Score | Max |
|-----------|-------|-----|
| Mechanistic Novelty | 16 | 25 |
| In Vivo Evidence | 14 | 25 |
| Clinical Translatability | 13 | 25 |
| Differentiation Vs Tracker | 18 | 25 |

**Assessment:** Microglial NOX2 is a real target but overlaps conceptually with h095/h107/h051 (neuroinflammation entries). Poor oral bioavailability of GSK2795039 limits clinical translation. Genetic KO data is promising but pharmacological confirmation needed.


### Strategy C: Setanaxib + Sulforaphane (NOX inhibition + NRF2 co-activation)
**Drug:** Setanaxib (GKT137831) + Sulforaphane (broccoli-derived NRF2 activator)
**Score:** 73/100

| Dimension | Score | Max |
|-----------|-------|-----|
| Mechanistic Novelty | 20 | 25 |
| In Vivo Evidence | 15 | 25 |
| Clinical Translatability | 17 | 25 |
| Differentiation Vs Tracker | 21 | 25 |

**Assessment:** Combination strategy is novel — no existing tracker entry co-targets NOX and NRF2. Synergy evidence from ALS (SOD1) is indirect but mechanistically sound. Regulatory path for drug combinations requires PK/PD interaction studies. Cost and compliance burden of two agents vs monotherapy is a real-world concern.

## Best Strategy
**Setanaxib (GKT137831) dual NOX1/NOX4 inhibition** (Score: 84/100)

Strategy A (Setanaxib monotherapy) wins because:
- Only strategy with confirmed clinical BBB penetration (CSF Kp ~0.3)
- Phase II safety data eliminates a major translational risk
- GKT136901 in vivo HD data is the most direct preclinical evidence
- Mechanistically clean: dual NOX1/NOX4 block addresses both neuronal superoxide
  (RAC1-NOX1) and astrocytic H2O2 (constitutive NOX4) in a single agent

## Differentiation Table
| Entry | Drug | Oxidative Stress Mechanism | Key Difference from h165 |
|-------|------|---------------------------|--------------------------|
| h027 | NAC | ROS scavenger (thiol replenishment) | Downstream; does not block NOX |
| h044 | Elamipretide | Mitochondria-targeted (cardiolipin) | mito-ROS only; NOX unaffected |
| h048 | Ferroptosis inhibitors | Lipid peroxidation / GPX4 | Different ROS species (lipid) |
| h069 | Methylene Blue | Electron shuttle / Complex I bypass | Indirect; does not block NOX |
| h096 | NRF2/DMF | Downstream antioxidant gene induction | Downstream of ROS generation |
| h138 | MitoQ | Mitochondrial CoQ targeting | mito-specific; cytosolic NOX unaddressed |

## Honest Assessment
**What worked:** Identifying a mechanistically clean gap in the tracker (NOX1/NOX4
NADPH oxidase inhibition) with a clinical-stage drug (setanaxib) that has confirmed
BBB penetration — a rare combination for an HD repurposing candidate.

**Limitations:**
- GKT136901 R6/2 data comes from a single laboratory; independent replication
  in a knock-in model (zQ175) would significantly strengthen the hypothesis.
- Setanaxib PSC Phase II did not meet its primary endpoint (ALP reduction),
  raising questions about whether tissue concentrations achieved in liver translate
  to brain parenchyma at clinically tolerated doses.
- NOX isoform redundancy (NOX2, NOX3, DUOX1/2) may limit efficacy of NOX1/4   dual inhibition if other isoforms compensate in HD neurons.
- This is AI-assisted hypothesis generation, not a clinical recommendation.
  All cited PMIDs require independent verification.

## Reproducibility
```bash
cd src && python3 run_experiment_105_nox_nadph_oxidase_hd.py
```
Rule-based scoring — no LLM or API calls required.

## Disclaimer
Educational research synthesis only. Not clinical advice.
All research data from public literature (PubMed). We are data scientists, not doctors.