# Experiment 22: adenosine A2A in HD, a Parkinson's target pointing the other way

**Date:** December 27, 2026
**Corpus:** 81 PubMed records, 2001 to 2025, gathered on 26 December 2026 by `src/gather_experiment_inputs.py`. This experiment's original searches returned ten papers, so they were loosened into their component concepts; both sets of strings are stored in the results file.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

The adenosine A2A receptor sits almost exclusively on striatopallidal medium spiny neurons, the population that dies first in HD, and A2A antagonists are already approved. The experiment asks whether that approval transfers.

## What the corpus supports

**The anatomy is right.** A2A receptors are specific to striatopallidal neurons, form heterotetramers with dopamine D2 receptors, and antagonism there is what produces the antiparkinsonian effect ([PMID 15219684](https://pubmed.ncbi.nlm.nih.gov/15219684/), [PMID 29053217](https://pubmed.ncbi.nlm.nih.gov/29053217/)). Istradefylline is approved as adjunctive therapy for Parkinson's off episodes ([PMID 33302331](https://pubmed.ncbi.nlm.nih.gov/33302331/)), so a tool compound with human safety data exists.

**A2A antagonism is protective in several acute injury models.** Istradefylline reduced behavioural abnormalities, neuroinflammation and neurodegeneration after small-vessel stroke in rats ([PMID 40565142](https://pubmed.ncbi.nlm.nih.gov/40565142/)), and A2A blockade protects against beta-amyloid toxicity, retinal ganglion cell death under pressure and cochlear excitotoxicity ([PMID 12711619](https://pubmed.ncbi.nlm.nih.gov/12711619/), [PMID 26054642](https://pubmed.ncbi.nlm.nih.gov/26054642/), [PMID 31408967](https://pubmed.ncbi.nlm.nih.gov/31408967/)).

## Why I would not carry that into HD, stated plainly

**The one human-relevant HD signal points the wrong way.** Caffeine, an adenosine receptor antagonist, is protective in Alzheimer's and Parkinson's at 3 to 5 mg/kg, but was found to be associated with an *earlier* age of onset of HD at intakes above 190 mg a day, with animal model results in HD described as equivocal ([PMID 28317317](https://pubmed.ncbi.nlm.nih.gov/28317317/)). That is an association in an observational dataset, not causal, and 190 mg is about two cups of coffee. But it is the only HD-specific direction in this corpus, and it is opposite to every other disease here.

**Chronic blockade degrades the BDNF machinery.** Most of BDNF's synaptic action at CA1 long-term potentiation requires A2A activation. Chronic oral KW-6002 in rats inhibited BDNF facilitation of LTP and reduced both mRNA and protein levels of full-length TrkB ([PMID 24747180](https://pubmed.ncbi.nlm.nih.gov/24747180/)). HD already has a BDNF delivery problem as one of its core lesions, so a drug that lowers TrkB is working against the grain of the disease in a way it does not in Parkinson's.

**Knocking the receptor out does not produce a clean phenotype.** A2A receptor null mice show widespread reductions in immediate early gene expression across striatum, cortex and hippocampus, a 45 percent fall in extracellular dopamine and a threefold rise in extracellular glutamate ([PMID 11432985](https://pubmed.ncbi.nlm.nih.gov/11432985/)). A threefold glutamate increase is not what you want to induce in a disease whose medium spiny neurons die from excitotoxicity.

**There is no HD efficacy study here at all.** Sixteen of the 81 papers mention HD and all but a few name it in a list. After loosening, this corpus is overwhelmingly Parkinson's: treatment reviews, dyskinesia, freezing of gait, istradefylline pharmacovigilance.

## What the corpus did find, by accident

The genuinely valuable result in this experiment is not about adenosine. The searches that reached for striatal cAMP turned up de novo PDE10A mutations causing childhood-onset chorea with bilateral striatal lesions ([PMID 27058447](https://pubmed.ncbi.nlm.nih.gov/27058447/)), which bears directly on experiment 17's PDE10A inhibitor hypothesis and which experiment 17's own searches missed. I have added it to that write-up. Two experiments searching adjacent biology found each other's most important paper, which argues for pooling these corpora rather than keeping them separate.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Score A2A antagonism in HD low, and record why.** Not for lack of a drug, but because the direction of effect looks disease-specific and the BDNF and glutamate consequences cut against HD specifically.
2. **The caffeine and age-of-onset association is worth chasing properly.** If it holds in a modern cohort it is a modifiable exposure, which is rare in HD, and it would also be a clean natural experiment on whether adenosine antagonism helps or harms here.
3. **Pool the corpora across experiments before scoring anything.** This is the second time one experiment's key evidence was sitting in another's file.

## Honest limits of this write-up

I read abstracts, not full text. The caffeine and age-of-onset finding reaches me through a review rather than the primary study, so neither the cohort nor the effect size is verified here, and age-of-onset associations in HD are heavily confounded by CAG length. Because this experiment's searches were loosened, much of the corpus is off-topic for HD, covering addiction, sleep, dystonia and oral cancer, and I have not used those.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 22   # 81 papers, no model
```
Raw records, with both the original and loosened searches: `data/experiment_022_results.json` on branch `claude/exp012-inputs-1798330495`.
