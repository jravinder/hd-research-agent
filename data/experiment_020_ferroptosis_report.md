# Experiment 20: ferroptosis and iron chelation, where the clinical evidence points the wrong way

**Date:** December 27, 2026
**Corpus:** 32 PubMed records, 2004 to 2026, every one with a full abstract, gathered on 26 December 2026 by `src/gather_experiment_inputs.py` from the experiment's own eight searches.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

Iron accumulates in HD brain, ferroptosis is an iron-dependent cell death, and deferiprone is an approved, brain-permeable iron chelator. On paper that is a complete repurposing argument. The experiment asks whether it survives contact with the clinical record.

## What the corpus supports

**Ferroptosis is a well-characterised mechanism with a clear master switch.** GPX4 is the enzyme that reduces phospholipid hydroperoxides, its loss is what defines ferroptosis, and deleting it in mouse forebrain neurons produces cognitive impairment and neurodegeneration ([PMID 28212525](https://pubmed.ncbi.nlm.nih.gov/28212525/), [PMID 37725216](https://pubmed.ncbi.nlm.nih.gov/37725216/)). The biology is not in doubt.

**Neuron types differ enormously in how vulnerable they are.** LUHMES dopaminergic neurons die from the ferroptosis inducer erastin at sub-micromolar concentrations, while SH-SY5Y-derived and neural stem cell-derived neurons are at least 50-fold less sensitive ([PMID 35922689](https://pubmed.ncbi.nlm.nih.gov/35922689/)). Susceptibility is a property of the cell type, which means nothing about dopaminergic neurons transfers automatically to striatal medium spiny neurons.

**Chelation does what it says to brain iron.** Across Friedreich's ataxia, pantothenate kinase-associated neurodegeneration and Parkinson's, deferiprone reliably lowers measurable iron in the targeted region ([PMID 21557313](https://pubmed.ncbi.nlm.nih.gov/21557313/), [PMID 28469157](https://pubmed.ncbi.nlm.nih.gov/28469157/)). Target engagement is not the problem.

## The problem, stated plainly

**In the two large randomised trials of brain iron chelation in neurodegeneration, the drug made patients worse.** FAIRPARK-II randomised 372 people with early, levodopa-naive Parkinson's. MDS-UPDRS total worsened by 15.6 points on deferiprone against 6.3 on placebo, a 9.3 point difference against the drug, p < 0.001, with nigrostriatal iron falling more on drug, plus two agranulocytosis and three neutropenia cases ([PMID 36449420](https://pubmed.ncbi.nlm.nih.gov/36449420/)). In early Alzheimer's, deferiprone lowered hippocampal iron and accelerated cognitive decline, driven by executive function, with increased frontal volume loss and neutropenia in 7.5 percent ([PMID 39495531](https://pubmed.ncbi.nlm.nih.gov/39495531/)). SKY and EMBARK add the same pattern: no motor benefit with levodopa, and worsening in treatment-naive patients ([PMID 39973479](https://pubmed.ncbi.nlm.nih.gov/39973479/)).

Two diseases, two mechanisms, same direction. Brain iron is doing something the chelation hypothesis did not account for, and lowering it is harmful rather than merely useless.

**One paper in this corpus disagrees, and it should not be trusted.** A 2026 meta-analysis of three deferiprone trials reports a benefit on MDS-UPDRS, with a pooled SMD of -0.69, a 95 percent confidence interval from -5.64 to 4.25 that crosses zero, a p value given as below 0.00001, and heterogeneity of 98 percent ([PMID 41790482](https://pubmed.ncbi.nlm.nih.gov/41790482/)). An interval that wide with that p value is internally inconsistent, and 98 percent heterogeneity across three trials means they should not have been pooled. It also contradicts the largest trial it includes.

**There is no HD ferroptosis data here at all.** Six of 32 papers mention HD and every one names it in a list of diseases. Nothing in this corpus measures GPX4, lipid peroxidation or labile iron in an HD model or in HD tissue, which is what the experiment's first search was asking for.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Any iron hypothesis in our tracker should be scored down, hard.** Not because iron is irrelevant to HD, but because the one tractable intervention has now failed in two diseases with harm rather than null results, at the same dose, with confirmed target engagement. That is the strongest disconfirming evidence in anything I have read across these experiments.
2. **The HD iron evidence exists, and this experiment's searches missed it.** Experiment 12 in this same set turned up a direct HD finding: iron activates IDO at an EC50 of 1.24 nM and neonatal iron supplementation worsened neurodegeneration in N171-82Q mice ([PMID 33989290](https://pubmed.ncbi.nlm.nih.gov/33989290/)). It points the same way as the trials, that iron matters, but that forcing it down is not obviously the move. Our searches should cross-check against the other experiments' corpora before concluding a topic is empty.
3. **If ferroptosis is to be tested in HD, test the cell type.** Medium spiny neuron vulnerability to erastin or RSL3 has not been measured in anything here, and the LUHMES result shows that number cannot be assumed from other neurons.

## Honest limits of this write-up

I read abstracts, not full text. Roughly a third of this corpus is off-target, covering ovarian follicles, retinal degeneration, epilepsy and itaconate chemistry, and I have not used those. My reading that the chelation trials show harm rather than noise rests on their primary outcomes as reported in the abstracts; the FAIRPARK-II result is also complicated by far more participants starting dopaminergic therapy in the deferiprone arm, 22.0 percent against 2.7 percent, which the authors note and which I cannot resolve from an abstract.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 20   # 32 papers, no model
```
Raw records: `data/experiment_020_ferroptosis_iron_chelation_results.json` on branch `claude/exp012-inputs-1798330495`.
