# Experiment 12: is the kynurenine pathway still a credible target in Huntington's disease?

**Date:** December 27, 2026
**Corpus:** 94 PubMed records, 1984 to 2027, every one with a full abstract, gathered on 26 December 2026 by `src/gather_experiment_inputs.py` from the experiment's own eight searches.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

The kynurenine pathway has been one of the longest-running target stories in HD, from the excitotoxic lesion models of the 1980s to a purpose-built inhibitor in HD mice. The experiment asks a plain question: after forty years, what does the literature actually support, and where exactly did it stop working?

## What the corpus supports

**The human tissue signal is real, and it is early.** In post-mortem HD brain, 3-hydroxykynurenine and quinolinic acid are raised three to tenfold in the neocortex and neostriatum at grade 0 and grade 1, and are unchanged or reduced by grade 2 and later; the cerebellum does not show it ([PMID 15571981](https://pubmed.ncbi.nlm.nih.gov/15571981/), [PMID 15206726](https://pubmed.ncbi.nlm.nih.gov/15206726/)). That is a narrow, specific, stage-dependent finding, not a general inflammation marker.

**The model chain is unusually complete.** A genome-wide yeast screen pulled out Bna4, the yeast KMO, as one of the strongest suppressors of mutant huntingtin fragment toxicity ([PMID 15806102](https://pubmed.ncbi.nlm.nih.gov/15806102/)). In a Drosophila HD model, both genetic and pharmacological KMO inhibition shifted the ratio toward kynurenic acid and reduced neurodegeneration, and feeding the metabolites themselves changed the outcome, which makes the metabolites causal rather than correlated ([PMID 21636279](https://pubmed.ncbi.nlm.nih.gov/21636279/), [PMID 22634544](https://pubmed.ncbi.nlm.nih.gov/22634544/)). Inhibiting the upstream enzyme TDO was protective too, and in flies that protection tracked the kynurenic acid to 3-HK ratio rather than tryptophan alone ([PMID 27114543](https://pubmed.ncbi.nlm.nih.gov/27114543/)).

## Where it stopped working, stated plainly

**Mice.** CHDI built a potent, selective, orally dosed KMO inhibitor, CHDI-340246. It did what it was designed to do: it lowered 3-HK and quinolinic acid, raised kynurenine and kynurenic acid in brain, and restored several electrophysiological abnormalities in HD mouse models, acutely and chronically. Across a comprehensive behavioural panel it did not significantly change the phenotype or the course of the disease ([PMID 27163548](https://pubmed.ncbi.nlm.nih.gov/27163548/)). That is the single most important paper in this corpus, and it is a negative result on the endpoints that matter clinically.

**One celebrated result was undercut.** The 2011 Cell report that the prodrug JM6 raised Ro 61-8048 levels and helped HD and Alzheimer's mice does not survive a pharmacokinetic follow-up: the Ro 61-8048 in plasma came from a sub-0.1 percent impurity in JM6, and JM6 is neither a prodrug for it nor a potent KMO inhibitor itself ([PMID 22942319](https://pubmed.ncbi.nlm.nih.gov/22942319/)).

**Getting into the brain was the practical blocker, and that part has moved.** Reviews from 2021 say the efficacy of KMO inhibitors in neurodegeneration has been limited by poor brain permeability ([PMID 33275878](https://pubmed.ncbi.nlm.nih.gov/33275878/)), and on the IDO1 side epacadostat, the inhibitor furthest along in humans, penetrates the rat blood-brain barrier poorly ([PMID 31010933](https://pubmed.ncbi.nlm.nih.gov/31010933/)). But a 2019 screen found 19 new KMO inhibitors, one neuroprotective in a fly HD model, and its prodrug variant 1b does cross the blood-brain barrier and lowers brain 3-hydroxykynurenine in mice ([PMID 31372510](https://pubmed.ncbi.nlm.nih.gov/31372510/)). So the usual explanation for the failed mouse behaviour, that the drug never got in, is no longer the whole story: CHDI-340246 reached the brain and moved the metabolites, and the behaviour still did not change.

## Six things in this corpus that are still open

These are ideas drawn from the reading, not validated claims, and none has been scored into the hypothesis tracker.

1. **The timing mismatch.** The metabolite shift is a grade 0 to 1 phenomenon that reverses later, yet the interventions have been tested against whole-course behavioural endpoints. A fair test of the pathway may be a pre-manifest or very early window, with the metabolite ratio as the stratifier.
2. **The endpoint mismatch.** CHDI-340246 moved electrophysiology and not behaviour. A 2025 paper reports that genetic KMO deletion preserves habituation in aged mice, which is a cognitive endpoint rather than a motor one ([PMID 41294839](https://pubmed.ncbi.nlm.nih.gov/41294839/)). Cognitive and circuit endpoints, which HD trials increasingly use anyway, were not where this was tested.
3. **The iron and microglia arm.** Iron directly activates IDO, with an EC50 of 1.24 nM on purified enzyme, and neonatal iron supplementation in N171-82Q mice increased microglial activation, shifted the metabolite profile and worsened neurodegeneration ([PMID 33989290](https://pubmed.ncbi.nlm.nih.gov/33989290/)). That links an upstream, modifiable input to the pathway, and it has not been tested the other way round in HD.
4. **Mutant huntingtin may be switching the pathway on, transcriptionally.** Expressing a mutant huntingtin fragment was enough to induce kynurenine pathway transcription in yeast, that induction depended on a histone deacetylase, and a neuroprotective HDAC inhibitor blocked pathway activation in HD mouse microglia in vivo ([PMID 18079112](https://pubmed.ncbi.nlm.nih.gov/18079112/)). That reframes the pathway as a downstream consequence with its own upstream switch, which is a different intervention point from the enzymes themselves.
5. **A metabolite nobody targeted.** Knocking down HAAO, the enzyme that degrades 3-hydroxyanthranilic acid, delays paralysis in C. elegans polyglutamine and amyloid-beta models, and supplementing the metabolite reproduces the effect, independently of aggregation ([PMID 38786006](https://pubmed.ncbi.nlm.nih.gov/38786006/)). Every HD effort went at KMO, IDO1 or TDO; this is a different node, pointing the opposite way.
6. **A non-metabolic role for KMO.** KMO physically interacts with soluble huntingtin exon 1 at the outer mitochondrial membrane, and polyglutamine expansion abolishes that interaction ([PMID 36140394](https://pubmed.ncbi.nlm.nih.gov/36140394/)). If part of KMO's relevance to HD is this interaction rather than metabolite flux, then enzyme inhibition was never the right lever, which would also explain a clean metabolic hit with no behavioural benefit.

## Honest limits of this write-up

I read abstracts, not full text, so quantitative details beyond what abstracts report are not checked here. The corpus is what the experiment's eight searches returned, and a 2027 IDO1 review in it ([PMID 42759824](https://pubmed.ncbi.nlm.nih.gov/42759824/)) still calls IDO1 a promising but unevaluated HD target, which tells you how little has actually been tested since 2016. Several supporting papers are about stroke, depression, epilepsy or cancer rather than HD, and I have not treated those as HD evidence. No model generated or scored any of this, and nothing here changes a published drug score.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 12   # 94 papers, no model
```
Raw records: `data/experiment_012_kynurenine_results.json` on branch `claude/exp012-inputs-1798330495`.
