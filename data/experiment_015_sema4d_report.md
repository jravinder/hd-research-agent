# Experiment 15: pepinemab and SEMA4D, a missed endpoint that is being described as a hit

**Date:** December 27, 2026
**Corpus:** 70 PubMed records, 2003 to 2026, gathered on 26 December 2026 by `src/gather_experiment_inputs.py`. This experiment's original searches returned almost nothing, so they were loosened into their component concepts; both the original and the loosened strings are stored in the results file.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

Pepinemab is the HD drug candidate with the most unusual mechanism: an antibody that blocks a signalling molecule to calm reactive astrocytes rather than to clear a protein. The experiment asks what the SIGNAL trial actually showed.

## What the corpus supports

**The target is present in human HD brain, and it does what the hypothesis needs.** SEMA4D is upregulated in neurons in post-mortem HD and Alzheimer's brain, with reactive astrocytes sitting in close proximity to the neurons expressing it, and antibody blockade prevents loss of GABAergic synapses and restores spatial memory in a mouse model ([PMID 35933420](https://pubmed.ncbi.nlm.nih.gov/35933420/)). In YAC128 mice, anti-SEMA4D immunotherapy improved neuropathology and, in the authors' own wording, "some" cognitive impairment ([PMID 25662335](https://pubmed.ncbi.nlm.nih.gov/25662335/)).

**Neuroinflammation in HD genuinely starts early.** PET with PK11195 shows increased microglial activation in both symptomatic and presymptomatic gene carriers, with striatal microglial activation correlating with D2 receptor dysfunction ([PMID 17352938](https://pubmed.ncbi.nlm.nih.gov/17352938/)). A drug aimed at glial reactivity therefore has a defensible early window.

**The antibody itself is well characterised and safe at dose.** VX15/2503 was raised in SEMA4D-deficient mice and humanised as an IgG4 ([PMID 26431358](https://pubmed.ncbi.nlm.nih.gov/26431358/)), and cancer trials in non-small cell lung cancer and melanoma establish tolerability and a recommended dose ([PMID 33820783](https://pubmed.ncbi.nlm.nih.gov/33820783/), [PMID 42982815](https://pubmed.ncbi.nlm.nih.gov/42982815/)). In SIGNAL, serious treatment-emergent adverse events were lower on drug than on placebo, 5 percent against 9 percent.

## What SIGNAL showed, stated plainly

SIGNAL randomised 265 gene expansion carriers, 179 early manifest and 86 late prodromal, to 18 monthly infusions. The coprimary outcomes in the early manifest cohort were a two-item cognitive assessment and clinical global impression of change. The cognitive differences at month 17 were -1.98 on one-touch stockings of Cambridge, 95 percent CI -4.00 to 0.05, one-sided p = 0.028, and 1.43 on paced tapping, 95 percent CI -0.37 to 3.23, one-sided p = 0.06. No significant treatment effect was seen on clinical global impression of change, and **the study did not meet its prespecified coprimary endpoints** ([PMID 35941373](https://pubmed.ncbi.nlm.nih.gov/35941373/)).

Both cognitive confidence intervals cross zero, and the p values are one-sided. A one-sided p of 0.028 corresponds to about 0.056 two-sided, which is the conventional threshold missed rather than met.

**The framing in the follow-up literature does not match that.** A 2025 review of the same programme states that pepinemab "has demonstrated a favorable safety profile and treatment benefits in fluid biomarkers, imaging endpoints, and measures of cognitive function that encourage continued development" ([PMID 40007468](https://pubmed.ncbi.nlm.nih.gov/40007468/)). Every individual word there may be defensible, and the trial did report secondary and exploratory signals, but a reader who sees only that sentence would not know the trial missed both coprimary endpoints. This is worth flagging because our own chatbot and hypothesis pages will cite reviews like this one, and a summary of a summary is where this kind of drift becomes a false claim.

**The preclinical synapse result is not from an HD model.** The GABAergic synapse rescue and spatial memory restoration in the astrocyte paper were obtained in the CVN Alzheimer's model; the HD contribution of that study is the immunohistochemistry showing SEMA4D upregulation ([PMID 35933420](https://pubmed.ncbi.nlm.nih.gov/35933420/)). The HD efficacy evidence rests on the 2015 YAC128 study.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Record endpoint status, not just direction, for every trial we cite.** "Showed benefit on cognitive measures" and "missed its coprimary endpoint" are both true of SIGNAL. Our hypothesis tracker should carry the second alongside the first, or it will overstate this drug, and others like it.
2. **The late prodromal cohort is the interesting one.** The microglial PET evidence says the target is engaged before symptoms, and SIGNAL's prodromal arm was 86 people, too small to settle anything. If this mechanism works anywhere it is probably there, which is an argument about trial design rather than about the molecule.
3. **Treat one-sided p values as a flag in our own reading.** Nothing in the paper is hidden, but a pipeline that extracts "p = 0.028" without the word "one-sided" will record a positive trial. That is a concrete thing to guard in our extraction code.

## Honest limits of this write-up

I read abstracts, not full text, so the fluid biomarker and imaging results the review refers to are not assessed here; they may well be substantive. Because this experiment's searches were loosened, the tail of this corpus drifts off-topic, into semaphorin 4D in bone and vascular biology and into general microglia and carotenoid reviews, and I have not used those. The arithmetic converting a one-sided p to two-sided is mine and assumes a symmetric test.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 15   # 70 papers, no model
```
Raw records, with both the original and loosened searches: `data/experiment_015_sema4d_neuroinflammation_results.json` on branch `claude/exp012-inputs-1798330495`.
