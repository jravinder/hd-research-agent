# Experiment #125 — Riluzole (Glutamate Excitotoxicity): The Only Uncovered Hypothesis With Completed HD-Specific Human Trial Data

**Date:** 2026-08-13  
**Hypothesis:** h005  
**Target:** Glutamate excitotoxicity — presynaptic release, postsynaptic NMDA receptor, and astrocytic reuptake nodes in HD striatal MSN vulnerability  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

Riluzole is the tracked hypothesis with no dedicated experiment that carries the deepest HD-specific human trial record of any uncovered candidate: the Huntington Study Group's 2003 tolerability trial (n=63) and the EHDN phase 3 trial (Landwehrmeyer et al. 2007, n=537, 3-year randomized placebo-controlled, 200 mg/day) were both run directly in HD patients — not borrowed safety data from a different disease, as with most other repurposing candidates in the tracker. The primary endpoint of slowing motor/functional decline was not met in the EHDN trial.

**Why this differs from mechanisms already tracked:** h065 (memantine/amantadine, postsynaptic NMDA blockade) and h125 (ceftriaxone, astrocytic GLT-1 upregulation, Experiment #64) both act on the same glutamate excitotoxicity cascade riluzole engages presynaptically, but at different synaptic nodes. This is the first experiment to compare all three glutamate-pathway strategies directly against each other on evidence, feasibility, and novelty grounds.

**Honest limitation:** riluzole is the strategy with the most HD-specific human data here, and that is precisely why its negative primary-endpoint result carries the most weight — this is not a hypothetical repurposing candidate awaiting its first human test, but a compound that has already been tried in HD at trial scale and did not clearly work. Any renewed interest would need a rationale for why a new trial (different dose, combination, or patient subgroup) would produce a different result rather than repeating EHDN.

## Strategies Evaluated

### Strategy A: Riluzole -- presynaptic glutamate release inhibition, HD-trial-tested (h005)
**Composite Score: 49.6/100**  
Evidence: 44 | Feasibility: 70 | Novelty: 30

**Rationale:** The only uncovered hypothesis with completed randomized trial data specifically in HD patients, not just an approved drug repurposed from another disease. HSG 2003 (n=63) established tolerability; the EHDN phase 3 trial (Landwehrmeyer et al. 2007, n=537, 3-year randomized placebo-controlled, 200 mg/day) is the largest and longest HD-specific interventional trial of any uncovered candidate in the tracker.

**Mechanism:** Riluzole blocks voltage-gated Na+ channels on presynaptic corticostriatal glutamatergic terminals and inhibits glutamate release, reducing excitotoxic drive onto NMDA/AMPA receptors on HD striatal MSNs -- the same excitotoxicity cascade engaged downstream by memantine's postsynaptic NMDA blockade (h065) and upstream by ceftriaxone's astrocytic GLT-1 reuptake enhancement (h125)

**Scoring breakdown:**
- +22: Only uncovered hypothesis with completed HD-specific randomized trial data (EHDN 2007, n=537, 3-year) rather than trial data borrowed from a different indication
- +14: FDA-approved since 1995 with a three-decade ALS safety record on top of the HD-specific trial experience -- the deepest combined human-dosing database of any uncovered candidate
- +8: Oral, generic, inexpensive, already well characterized pharmacokinetically in the HD population specifically
- -20: The EHDN trial's primary endpoint (slowing functional/motor decline) was not met -- this is a real HD-specific efficacy failure, not an absence of evidence
- -14: Already-tracked evidence_against notes a 2026 systematic review finding limited evidence for glutamatergic drugs on cognitive/functional HD outcomes, motor effects only
- -12: Lowest novelty of the three strategies -- riluzole in HD has been directly tested and largely exhausted as a monotherapy question for two decades

### Strategy B: Memantine/amantadine -- postsynaptic NMDA receptor blockade (h065, comparator)
**Composite Score: 49.3/100**  
Evidence: 40 | Feasibility: 68 | Novelty: 38

**Rationale:** The already-tracked comparator blocking the same excitotoxic cascade one synaptic step downstream of riluzole, at the postsynaptic NMDA receptor itself rather than at presynaptic glutamate release.

**Mechanism:** Memantine is a low-affinity, voltage-dependent NMDA receptor open-channel blocker that preferentially blocks pathological extrasynaptic NMDA receptor activity implicated in mHTT-driven MSN excitotoxicity, while sparing physiological synaptic NMDA signaling needed for normal plasticity -- a receptor-selective mechanism riluzole's upstream release inhibition cannot replicate

**Scoring breakdown:**
- +16: Extrasynaptic-selective NMDA blockade is mechanistically closer to the specific HD MSN vulnerability described in the literature than riluzole's non-selective presynaptic release inhibition
- +10: Two independently approved, decades-generic compounds (memantine for Alzheimer's, amantadine for PD) give redundant real-world dosing safety in older CNS-disease populations similar in age to HD cohorts
- -18: No completed HD-specific randomized efficacy trial of the scale or duration of riluzole's EHDN study exists for memantine or amantadine
- -10: Small open-label and pilot HD studies of memantine exist but are underpowered and have not been replicated at trial scale

### Strategy C: Ceftriaxone -- astrocytic GLT-1/EAAT2 reuptake upregulation (h125, comparator, Experiment #64)
**Composite Score: 40.9/100**  
Evidence: 38 | Feasibility: 42 | Novelty: 44

**Rationale:** The already-tracked comparator acting furthest upstream of the three, by enhancing astrocytic glutamate clearance rather than blocking release (riluzole) or blocking the postsynaptic receptor (memantine).

**Mechanism:** Ceftriaxone transcriptionally upregulates GLT-1/EAAT2, the primary astrocytic glutamate transporter, increasing synaptic glutamate clearance capacity and lowering ambient extracellular glutamate available to drive excitotoxic NMDA/AMPA signaling on HD striatal MSNs -- restoring a clearance mechanism reported as downregulated in HD astrocytes, rather than directly antagonizing release or receptor activity

**Scoring breakdown:**
- +16: Targets glutamate clearance capacity directly, addressing a reported HD-specific astrocytic deficit rather than only symptomatically dampening excitotoxic signaling
- +10: Repurposed FDA-approved antibiotic with an existing ALS-trial dosing precedent (ceftriaxone 4g/day IV) for chronic CNS glutamate-clearance repurposing
- -22: IV-only dosing route makes chronic HD maintenance therapy far less feasible than riluzole's or memantine's oral administration
- -14: No completed HD-specific human efficacy trial exists -- the ALS ceftriaxone trial (Cudkowicz et al. 2014) was itself negative on its primary survival endpoint

## Conclusions

**Best strategy: Riluzole -- presynaptic glutamate release inhibition, HD-trial-tested (h005) (Score: 49.6/100)**

Riluzole (h005) scores highest here on the strength of being the only strategy of the three with a completed, adequately powered HD-specific randomized trial (EHDN, n=537) — the deepest disease-specific human evidence of any uncovered candidate in the tracker, oral dosing, and decades of independent ALS safety experience on top. It loses the most points for the plainest reason: that trial's primary endpoint failed, and a 2026 systematic review found only limited evidence for glutamatergic drugs on HD cognitive/functional outcomes beyond motor symptoms. Memantine (h065) offers a mechanistically more selective postsynaptic blockade (extrasynaptic NMDA-preferring) but lacks a trial of comparable scale in HD. Ceftriaxone (h125) targets the clearance side of the same cascade with a genuinely different mechanism, but its IV-only route and its own negative ALS trial precedent (Cudkowicz 2014) leave it the least clinically practical of the three for chronic HD dosing.

Recommended next steps:
1. Re-examine EHDN trial subgroup and secondary-endpoint data (chorea severity specifically, rather than composite functional decline) for any signal that could justify a narrower, better-targeted follow-up trial rather than treating the 2007 result as a closed question
2. Test riluzole in combination with a postsynaptic or clearance-side strategy (memantine or a GLT-1 upregulator) in HD mouse models, since single-node glutamate interventions have each individually underperformed and combination blockade across the release/receptor/clearance triad is untested in HD
3. If pursuing memantine or ceftriaxone as alternatives, prioritize generating trial-scale HD-specific efficacy data before further mechanistic scoring, since neither currently has evidence comparable in depth to riluzole's
4. Treat riluzole's negative trial as informative rather than simply discouraging — it substantially de-risks the excitotoxicity hypothesis class as a monotherapy target in HD and should shift future glutamate-pathway proposals toward combination or patient-stratified designs

**Honest assessment:** riluzole ranks first here on depth of HD-specific clinical evidence, not on demonstrated efficacy — its trial already ran and did not meet its primary endpoint. That makes it the most clinically de-risked but least encouraging of the three strategies compared, a distinction the composite score alone does not fully capture.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._