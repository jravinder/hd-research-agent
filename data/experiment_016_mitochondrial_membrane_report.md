# Experiment 16: the mitochondrial membrane in HD, and whether a cardiolipin drug has a case

**Date:** December 27, 2026
**Corpus:** 32 PubMed records, 1998 to 2026, every one with a full abstract, gathered on 26 December 2026 by `src/gather_experiment_inputs.py` from the experiment's own eight searches.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

HD has a specific mitochondrial lesion, not a vague one: complex II. The experiment asks whether the structural side of that, the inner membrane and its cristae, is a target in its own right, and whether elamipretide, a cardiolipin-binding peptide already in human trials for another disease, has any basis for being tried in HD.

## What the corpus supports

**The complex II deficit is specific and protein-level.** The 30 kDa iron-sulfur and 70 kDa FAD subunits of complex II are preferentially reduced in HD patient striatum, and expressing an N-terminal mutant huntingtin fragment in striatal neurons reproduces that loss and the enzyme's reduced dehydrogenase activity, without a fall in mRNA ([PMID 16452635](https://pubmed.ncbi.nlm.nih.gov/16452635/)). A post-translational loss of two named subunits is a much tighter finding than "mitochondrial dysfunction".

**The regional vulnerability matches the enzyme.** Complex I inhibitors reproduce Parkinson's and hit nigral dopamine neurons; the complex II inhibitor 3-nitropropionic acid reproduces HD and hits caudate-putamen medium spiny neurons, and in HD itself it is succinate dehydrogenase that is selectively impaired in those same neurons ([PMID 18615133](https://pubmed.ncbi.nlm.nih.gov/18615133/)). Presymptomatic R6/2 mice depolarise more than wild type in response to the same dose of 3-NP, so the genetic lesion sensitises the cell to the metabolic one ([PMID 14962736](https://pubmed.ncbi.nlm.nih.gov/14962736/)).

**The membrane itself is visibly wrong, and it is wrong outside the brain too.** Three-dimensional electron microscopy in native brain tissue shows a disrupted mitochondrial network in HD mouse medium spiny neurons ([PMID 38840253](https://pubmed.ncbi.nlm.nih.gov/38840253/)). Cultured skin fibroblasts from ten HD patients show disrupted cristae organisation and fission, with matching functional changes ([PMID 35946926](https://pubmed.ncbi.nlm.nih.gov/35946926/)), and a skin biopsy from one patient found every mitochondrion in the apocrine secretory cells rounded with disrupted cristae and some enlarged fourfold ([PMID 22985800](https://pubmed.ncbi.nlm.nih.gov/22985800/)). Skeletal muscle respiratory chain activity, by contrast, was not significantly different from controls in twelve patients ([PMID 17557337](https://pubmed.ncbi.nlm.nih.gov/17557337/)), so this is not a uniform systemic defect.

## Where the elamipretide case is thin, stated plainly

**There is no HD data on it. None.** The corpus has a review of elamipretide across neurodegeneration ([PMID 35111001](https://pubmed.ncbi.nlm.nih.gov/35111001/)) and a stroke study combining it with nicotinamide mononucleotide ([PMID 42443448](https://pubmed.ncbi.nlm.nih.gov/42443448/)), and neither touches HD. The drug's logic in HD is an inference from the cristae phenotype, nothing more.

**Its best human evidence is weaker than it is usually described.** In Barth syndrome, the condition whose whole mechanism is abnormal cardiolipin, the randomised placebo-controlled crossover part of the phase 2/3 trial met neither primary endpoint. The improvements in six-minute walk distance and symptom score came from the open-label extension at 36 weeks, with ten subjects and eight reaching that point ([PMID 33077895](https://pubmed.ncbi.nlm.nih.gov/33077895/)). An uncontrolled extension in eight people is not a result you extrapolate into a new disease.

**Most of what looks like HD neuroprotection here is 3-NP rat work.** Thymoquinone nanoparticles, L-theanine, probucol, Withania somnifera root extract, rivastigmine and others all protect rats against 3-NP. These share a shape: a toxin that acutely poisons complex II, an antioxidant given alongside it, and an oxidative-stress readout. None of them tests whether the compound does anything in a mouse carrying the HD mutation, and 3-NP is explicitly a toxin model rather than a genetic one ([PMID 36738367](https://pubmed.ncbi.nlm.nih.gov/36738367/)). I would not count any of them as HD evidence.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Test cardiolipin before testing a cardiolipin drug.** The question that decides whether elamipretide has any business in HD is whether cardiolipin itself is altered in HD mitochondria. Nothing in this corpus reports that, despite it being one of the experiment's own search terms. That absence is the finding, and it is a measurable gap rather than a speculative one.
2. **HD patient fibroblasts are a cheap first assay.** The cristae phenotype is present and quantifiable in skin fibroblasts from patients ([PMID 35946926](https://pubmed.ncbi.nlm.nih.gov/35946926/)), so a membrane-targeted compound can be asked whether it restores cristae organisation in human HD cells before anyone proposes an animal study.
3. **Separate the toxin literature from the genetic literature when scoring anything.** A compound with only 3-NP evidence should not be scored as having HD model support. Our own hypothesis tracker should probably record which model type each piece of evidence came from, because this corpus shows how easily the two get blended.

## Honest limits of this write-up

I read abstracts, not full text. The searches that were meant to find cardiolipin and elamipretide work in HD returned general neurodegeneration and Barth syndrome papers instead, which is why this write-up ends up being partly about an absence. Two records in the corpus (a muscle biopsy ultrastructure study and an embryonic stem cell paper) are not about HD and I have not used them. The claim that nothing links cardiolipin composition to HD is a claim about these 32 papers, not about the whole literature.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 16   # 32 papers, no model
```
Raw records: `data/experiment_016_mitochondrial_membrane_results.json` on branch `claude/exp012-inputs-1798330495`.
