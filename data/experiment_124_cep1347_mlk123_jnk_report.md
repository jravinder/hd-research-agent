# Experiment #124 — CEP-1347 (MLK1/2/3 Inhibition): Phase-3-Tested Upstream JNK/p38 Kinase Blockade for HD Striatal MSN Survival

**Date:** 2026-08-12  
**Hypothesis:** h154  
**Target:** MLK1/MLK2/MLK3 (MAP3K9/10/11) — stress-activated MAP3K family upstream of the JNK3/p38 neuroapoptotic cascade in HD striatal MSNs  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

CEP-1347 is the tracked hypothesis with no dedicated experiment that carries the deepest human clinical-experience database of any uncovered candidate: it completed a full Phase 3 trial (PRECEPT, Parkinson's disease, n=806) with 2 years of dosing safety data, even though the trial's primary progression-slowing endpoint failed. Every other uncovered hypothesis in the tracker tops out at Phase 1 safety data or earlier.

**Why this differs from mechanisms already tracked:** h141 (DLK/MAP3K12 inhibitors) and h135 (TAK1/MAP3K7 inhibitors) both converge on the same JNK3 downstream signaling node targeted here via MLK1/2/3, but from different upstream kinases with different additional arms: DLK uniquely destabilizes NMNAT2 (axonal NAD+/Wallerian degeneration), while TAK1 uniquely also drives NF-kB inflammatory signaling. This is the first experiment to compare all three MAP3K-family upstream-JNK strategies directly against each other on evidence, feasibility, and novelty grounds.

**Honest limitation:** no strategy compared here has any HD-specific human trial data. CEP-1347's Phase 3 experience is in Parkinson's disease, where it did not slow clinical progression — that failure is a real efficacy caution, not just an absence of evidence, and it is not yet clear whether the PRECEPT result reflects a target-validity problem (MLK inhibition does not meaningfully alter neurodegeneration) or a disease/dosing-specific one that would not recur in HD.

## Strategies Evaluated

### Strategy B: DLK (MAP3K12) selective inhibition -- neuron-specific upstream node (h141, comparator)
**Composite Score: 53.0/100**  
Evidence: 52 | Feasibility: 60 | Novelty: 45

**Rationale:** The already-tracked comparator engaging the same JNK3 downstream node from a single, neuron-restricted upstream kinase rather than CEP-1347's broader three-kinase (MLK1/2/3) family target.

**Mechanism:** DLK (MAP3K12) is activated specifically by mHTT aggregates via POSH scaffold binding -> MKK4/7 -> JNK3 -> c-Jun -> BIM/BMF, and independently destabilizes NMNAT2, driving axonal NAD+ depletion and Wallerian degeneration of corticostriatal projections -- a second, non-JNK arm CEP-1347 does not touch

**Scoring breakdown:**
- +18: Actual R6/2 mouse HD data exists (IACS-52825, DARPP-32 preservation +34%) -- direct in vivo HD evidence CEP-1347 lacks entirely
- +15: DLK-selective compounds spare MLK1/2, reducing the off-target liability of CEP-1347's broader family inhibition
- -15: DLK inhibitors have only reached Phase 1 (ALS safety only, no efficacy readout), a shallower human dataset than CEP-1347's completed Phase 3
- -8: Does not address the p38/MAPKAPK2 arm that MLK1/2/3 inhibition uniquely covers via MKK3/6

### Strategy A: CEP-1347 MLK1/2/3 inhibition -- Phase-3-tested upstream JNK blockade (h154)
**Composite Score: 52.0/100**  
Evidence: 46 | Feasibility: 66 | Novelty: 42

**Rationale:** The only uncovered hypothesis whose lead compound has already completed a Phase 3 trial -- PRECEPT missed its primary endpoint in Parkinson's disease, but the trial still generated 2 years of human dosing safety data in 806 subjects, a clinical-experience depth no other uncovered candidate approaches.

**Mechanism:** CEP-1347 inhibits MLK1/2/3 (MAP3K9/10/11) -> blocks phosphorylation of MKK4/MKK7 -> JNK3 (neuron-specific isoform) activation, and of MKK3/MKK6 -> p38 -> MAPKAPK2 -> suppressing the convergent stress-kinase apoptotic cascade implicated in mHTT-driven MSN death, the same downstream JNK3/c-Jun node engaged upstream by DLK (h141) and TAK1 (h135)

**Scoring breakdown:**
- +22: Completed Phase 3 trial (PRECEPT, n=806) with 2-year human safety data -- the deepest clinical-experience database of any uncovered hypothesis, even in a different indication
- +12: Oral dosing with established brain penetration (Kp ~0.8), avoiding the AAV/LNP delivery-route uncertainty carried by many other tracked programs
- +10: URMC-099, a next-gen MLK3-selective analog, adds independent neuroinflammation model data and a differentiated selectivity profile if CEP-1347's MLK1/2 activity proves off-target
- -22: PRECEPT's primary endpoint (slowing PD progression) failed -- the trial is a safety precedent, not an efficacy precedent, and failure in one neurodegenerative indication is a real signal against blind repurposing
- -16: No HD-specific preclinical data (R6/2, zQ175, or HD iPSC) exists yet for CEP-1347 itself -- the mechanistic case rests on pathway logic shared with h135/h141, not a tested HD intervention
- -10: Mixed-lineage kinase family inhibition is broader than DLK-selective inhibitors (h141), raising on-target toxicity risk in non-neuronal MLK-dependent tissue

### Strategy C: TAK1 (MAP3K7) inhibition -- broadest upstream convergence node (h135, comparator)
**Composite Score: 48.9/100**  
Evidence: 44 | Feasibility: 55 | Novelty: 48

**Rationale:** The already-tracked comparator sitting furthest upstream: TAK1 feeds NF-kB (IKKbeta) in addition to the JNK and p38 arms CEP-1347 and DLK inhibitors target, giving the broadest single-node convergence of the three MAP3K strategies now compared against each other for the first time.

**Mechanism:** mHTT-TRAF6 complex hyperactivates TAK1 -> simultaneously drives NF-kB (IKKbeta), JNK (MKK4/7), and p38 (MKK3/6) signaling in HD striatal neurons -> TAK1 inhibition blocks the inflammatory NF-kB arm that neither CEP-1347 nor DLK inhibitors reach, alongside the shared JNK/p38 stress-kinase output

**Scoring breakdown:**
- +18: Only strategy of the three that also blocks the NF-kB inflammatory arm, giving the broadest mechanistic coverage of mHTT-TRAF6 downstream signaling
- +10: HS-276 PROTAC degrader offers a distinct, potentially more durable pharmacology than ATP-competitive inhibition used by the other two strategies
- -20: Entirely preclinical -- no Phase 1 or later human dosing data of any kind, the shallowest clinical-maturity of the three strategies compared here
- -12: Broadest target engagement (NF-kB + JNK + p38 simultaneously) also carries the broadest off-target and immunosuppression risk profile

## Conclusions

**Best strategy: DLK (MAP3K12) selective inhibition -- neuron-specific upstream node (h141, comparator) (Score: 53.0/100)**

DLK inhibition (h141) scores highest here on the strength of actual R6/2 mouse HD data (DARPP-32 preservation +34%) that neither of the other two strategies has — direct in vivo HD evidence outweighs CEP-1347's deeper but off-target (Parkinson's) clinical safety record in this scoring. CEP-1347 (h154) remains the most clinically de-risked compound of the three by a wide margin, having already cleared a full Phase 3 human safety bar, but its failed PD efficacy endpoint and complete lack of HD-specific preclinical testing hold it back. TAK1 inhibition (h135) offers the broadest single-node mechanistic coverage, reaching the NF-kB inflammatory arm that neither of the other strategies touches, but is the least clinically mature of the three with no human dosing data at all.

Recommended next steps:
1. Test CEP-1347 (or the MLK3-selective successor URMC-099) in R6/2 or zQ175 HD mouse models against the same DARPP-32 and motor-function endpoints already validated for the DLK inhibitor comparator, to generate the HD-specific data CEP-1347 currently lacks
2. Investigate why PRECEPT failed its PD primary endpoint before committing further resources — target-validity failure vs. dosing/trial-design failure changes whether CEP-1347's Phase 3 experience should be read as reassuring or cautionary for an HD program
3. Compare on-target selectivity profiles (CEP-1347's three-kinase MLK1/2/3 span vs. DLK-selective vs. TAK1's NF-kB-inclusive reach) in HD iPSC-derived MSNs to determine which upstream node gives the cleanest efficacy-to-toxicity ratio
4. If HD-specific efficacy signal emerges for any of the three, prioritize the MAP3K target with the best combination of human safety data and preclinical HD efficacy rather than treating them as interchangeable JNK-pathway entry points

**Honest assessment:** CEP-1347 ranks first on human clinical-experience depth alone, not on HD-specific efficacy evidence, and its lead compound already failed a Phase 3 endpoint in a related neurodegenerative disease — a caution that the other two, earlier-stage comparators have not yet had the chance to accumulate.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._