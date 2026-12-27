# Experiment 14: cognitive symptoms in HD, where the first move may be taking a drug away

**Date:** December 27, 2026
**Corpus:** 48 PubMed records, 2001 to 2025, every one with a full abstract, gathered on 26 December 2026 by `src/gather_experiment_inputs.py` from the experiment's own eight searches.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

Cognitive decline in HD starts early, sometimes before motor signs, and there is no approved treatment for it. The experiment asks whether the cholinergic drugs that are used in other dementias have a case here, and what else the literature points at.

## What the corpus supports

**The cholinesterase inhibitor answer is in, and it is no.** A 2025 systematic review found five eligible studies in HD: three randomised trials, one extension and one retrospective case-control, covering rivastigmine, memantine and donepezil. Only two had follow-up beyond eight months, cognitive measures varied widely, and none showed a significant improvement in cognition ([PMID 40791064](https://pubmed.ncbi.nlm.nih.gov/40791064/)). A 2013 review of six studies reached the same conclusion ([PMID 24255877](https://pubmed.ncbi.nlm.nih.gov/24255877/)). Twelve years apart, the same answer, on a drug class borrowed from Alzheimer's.

**The reason may be that HD's cholinergic problem is the opposite shape.** Post-mortem human and mouse work suggests HD loses the agonist, acetylcholine itself, rather than the receptors, which is why blocking its breakdown does little ([PMID 28025093](https://pubmed.ncbi.nlm.nih.gov/28025093/)). Striatal cholinergic interneurons supply a permissive signal that allows cortico-striatal plasticity, the cellular substrate of procedural learning, and that role is far less studied than the dopaminergic side ([PMID 26095280](https://pubmed.ncbi.nlm.nih.gov/26095280/)).

**Receptor agonism, as opposed to inhibiting breakdown, has a real result.** Chronic varenicline, an approved partial nicotinic agonist, improved motor coordination, delay-dependent memory and depressive-like behaviour in 15-month-old YAC128 mice, a genetic model at late stage, with accompanying neuropathological changes ([PMID 28025093](https://pubmed.ncbi.nlm.nih.gov/28025093/)). A late-stage benefit in a knock-in or transgenic model is rare in this literature, and it fits the agonist-loss account rather than contradicting it.

## The finding I did not expect

**The drugs HD patients are already taking may be part of the cognitive problem.** Antidopaminergic medications, VMAT2 inhibitors and antipsychotics, are standard for chorea and behavioural symptoms. A 2025 review reports a mounting body of evidence associating their use with worse clinical measures of cognitive function and functional impairment, notes that it is unclear whether they affect progression or merely mimic and exacerbate the symptoms being measured, and argues that trial designs must account for concomitant use when reading Total Functional Capacity, Stroop Word Reading and Symbol Digit Modalities ([PMID 39973394](https://pubmed.ncbi.nlm.nih.gov/39973394/)).

That reframes the question. If the measured cognitive decline in a trial population is partly iatrogenic, then the first intervention worth testing is a careful review of existing medication rather than adding another drug, and every cognitive trial in HD is being read through a confound nobody controls for.

## Where the rest of the corpus is weak

**The nicotinic neuroprotection papers are toxin studies.** Nicotine, tropisetron, PHA 543613 and vitamin D3 all protect rats against 3-nitropropionic or quinolinic acid injury ([PMID 16140176](https://pubmed.ncbi.nlm.nih.gov/16140176/), [PMID 38513929](https://pubmed.ncbi.nlm.nih.gov/38513929/), [PMID 29722329](https://pubmed.ncbi.nlm.nih.gov/29722329/)). As in experiment 16, these are acute chemical lesions, not the HD mutation, and I would not score them as HD evidence.

**One slice study complicates the cholinergic story.** In YAC128 cortico-striatal slices, evoked dopamine was increased and endocannabinoid release reduced, while acetylcholine signalling patterns remained relatively intact ([PMID 39716682](https://pubmed.ncbi.nlm.nih.gov/39716682/)). If acetylcholine signalling is comparatively preserved in a premanifest genetic model, the cholinergic deficit may be later or more selective than the agonist-loss argument implies.

**A quarter of this corpus is not about HD at all.** Cognitive training in ADHD, fragile X and multiple sclerosis, methylphenidate after paediatric brain injury, gaming performance on an algae supplement and the global burden of stroke all arrived through the broad final search. They are noise.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Treat antidopaminergic co-medication as a variable, not background.** This is cheap to check and affects how every cognitive result in HD should be read, including any our own pipeline cites.
2. **Varenicline deserves a score in our tracker, and does not appear to have one.** An approved oral drug with a positive late-stage result in a genetic HD model, on motor, cognitive and affective measures at once, is exactly the shape of hypothesis this project exists to surface.
3. **Stop borrowing the Alzheimer's playbook.** Cholinesterase inhibition has now failed twice over in HD across twelve years. The mechanistic reason, agonist loss rather than receptor loss, is in this corpus and points at a different class.

## Honest limits of this write-up

I read abstracts, not full text. The claim that antidopaminergic medication harms cognition in HD comes from one review summarising other work, and I have not read the underlying studies; it is a hypothesis worth testing, not an established effect. The varenicline study is a single paper with one dose and one mouse model, and whether its cognitive effects were genotype-specific cannot be fully resolved from the abstract, which reports some improvements as genotype-independent.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 14   # 48 papers, no model
```
Raw records: `data/experiment_014_cognitive_pharmacotherapy_results.json` on branch `claude/exp012-inputs-1798330495`.
