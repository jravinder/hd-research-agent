# Experiment 13: complement in HD, the strongest preclinical package in this whole set

**Date:** December 27, 2026
**Corpus:** 69 PubMed records, 1985 to 2025, gathered on 26 December 2026 by `src/gather_experiment_inputs.py`. This experiment's original searches returned twelve papers, so they were loosened into their component concepts; both sets of strings are stored in the results file.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

HD kills a specific circuit despite mutant huntingtin being expressed everywhere. The experiment asks whether the complement cascade, the system that tags synapses for microglial removal during development, explains that selectivity, and whether blocking it helps.

## What the corpus supports

**This is the most complete evidence chain I have read across these twelve experiments.** One 2023 study runs the whole way through ([PMID 37814059](https://pubmed.ncbi.nlm.nih.gov/37814059/)):

- In post-mortem human HD tissue, cortico-striatal synaptic connections are selectively lost, and complement proteins are increased and localised to those synaptic elements.
- In the cerebrospinal fluid of **premanifest** patients, those secreted innate immune molecules are elevated and correlate with established measures of disease burden.
- In genetic mouse models, complement proteins mark cortico-striatal synapses for microglial removal early in pathogenesis, and the process requires mutant huntingtin in both cortical and striatal neurons, which is a mechanism for regional selectivity rather than a restatement of it.
- A C1q function-blocking antibody, or genetic removal of a microglial complement receptor, prevented synapse loss, increased excitatory input to the striatum, and rescued visual discrimination learning and cognitive flexibility deficits.

Human tissue, a premanifest human biomarker, a selectivity mechanism, and rescue with a therapeutically relevant antibody, in one paper.

**An independent line converges on the same pathway.** Deleting Tyrobp in Q175 mice reduced microglial disease-associated gene expression, mitigated astrogliosis and motor deterioration, restored PSD-95 levels, and specifically reduced C1q and complement pathway components; the TYROBP network is overactivated in human HD putamen ([PMID 38459557](https://pubmed.ncbi.nlm.nih.gov/38459557/)). Two different entry points, both ending at complement and both improving outcomes.

**And the glial logic joins up with experiment 15.** A1 neurotoxic astrocytes are induced by microglia secreting IL-1alpha, TNF and C1q, those three being necessary and sufficient, and A1 astrocytes are abundant in HD brain ([PMID 28099414](https://pubmed.ncbi.nlm.nih.gov/28099414/)). C1q therefore sits upstream of the astrocyte reactivity that pepinemab is trying to calm from a different direction.

**Clinically usable complement drugs already exist.** Sutimlimab, an anti-C1s antibody, is established in cold agglutinin disease ([PMID 33826820](https://pubmed.ncbi.nlm.nih.gov/33826820/)) and avacopan, an oral C5a receptor inhibitor, replaced glucocorticoids for remission induction in ANCA-associated vasculitis in a phase 3 trial ([PMID 33596356](https://pubmed.ncbi.nlm.nih.gov/33596356/)). So this is not a target waiting on chemistry.

## What stands between this and a trial, stated plainly

**The approved drugs are the wrong ones.** Sutimlimab and avacopan were built for peripheral, antibody-driven and vessel-driven disease. The relevant HD target is C1q tagging synapses inside the brain, and the blood-brain barrier is named as the central obstacle to manipulating complement in the CNS ([PMID 30886620](https://pubmed.ncbi.nlm.nih.gov/30886620/)). The HD result used a function-blocking antibody in mice; translating it needs a brain-exposed anti-C1q programme, not a repurposed prescription.

**Complement is not optional machinery.** The same review stresses that complement has real roles in CNS development, homeostasis and regeneration throughout life. Long-term C1q blockade in a slowly progressing disease is a different risk proposition from a 26-week course in haemolytic anaemia, and nothing here addresses it.

**The rescued endpoints are cognitive, in young animals.** Visual discrimination learning and cognitive flexibility were rescued at an early stage. Whether blocking synapse tagging later, in people who have already lost those synapses, does anything is not addressed by any paper here. As in experiments 12 and 17, the window looks early.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **This deserves the highest score of anything in these twelve experiments, and it should say why.** Not because complement is fashionable, but because it is the only hypothesis here with human tissue, a premanifest human biomarker and a rescue experiment pointing the same way.
2. **The CSF complement measurement is the practical near-term item.** It is already shown to track disease burden before symptoms, which makes it a candidate stratifier for any early-intervention trial, including trials of entirely different mechanisms.
3. **Check whether an anti-C1q programme is in HD trials now.** This corpus names a "therapeutically relevant" antibody without naming a clinical programme, and our own searches for specific drug names returned only the peripheral complement drugs. That is a registry question, not a literature question.

## Honest limits of this write-up

I read abstracts, not full text. Most of the strength above rests on a single 2023 paper, which I have not seen replicated here, and the loosened searches pulled in a large tail of clinical haematology and vasculitis literature plus some records that are not papers at all, including a conference abstract book; I have not used those. Whether a brain-exposed anti-C1q antibody exists in HD development is explicitly unresolved in this write-up.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 13   # 69 papers, no model
```
Raw records, with both the original and loosened searches: `data/experiment_013_complement_results.json` on branch `claude/exp012-inputs-1798330495`.
