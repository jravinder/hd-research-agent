# Experiment 23: thiamine, biotin and the TCA cycle, a proof of principle with no HD data behind it

**Date:** December 27, 2026
**Corpus:** 87 PubMed records, 1978 to 2026, gathered on 26 December 2026 by `src/gather_experiment_inputs.py`. This experiment's original searches returned five papers, so they were loosened into their component concepts; both sets of strings are stored in the results file.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

HD striatum has an energy problem. Thiamine is the cofactor for the rate-limiting enzymes of exactly that kind of energy production. The experiment asks whether a vitamin could do anything here.

## What the corpus supports

**There is a disease where high-dose vitamins reverse basal ganglia destruction, and it is instructive.** Biotin-thiamine-responsive basal ganglia disease, caused by SLC19A3 thiamine transporter mutations, presents as subacute encephalopathy progressing to rigidity, dystonia and death, with bilateral necrosis of the head of the caudate and partial or complete putamen involvement on MRI. Symptoms disappear within days on high-dose biotin ([PMID 15871139](https://pubmed.ncbi.nlm.nih.gov/15871139/)), and the carrier frequency is about 1 in 232, making the disease more common than previously thought ([PMID 28402605](https://pubmed.ncbi.nlm.nih.gov/28402605/)). So a striatal energy-failure phenotype that looks clinically HD-like can be fully reversible with a cheap vitamin, if the lesion is transport of that vitamin.

**The mechanism of thiamine-dependent neurodegeneration is well mapped.** The earliest metabolic consequence of thiamine deficiency is selective loss of alpha-ketoglutarate dehydrogenase, the rate-limiting TCA cycle enzyme, with region-selective neuronal death following ([PMID 15953809](https://pubmed.ncbi.nlm.nih.gov/15953809/), [PMID 9699919](https://pubmed.ncbi.nlm.nih.gov/9699919/)). Notably, excitotoxicity is not the whole story there: MK-801 did not protect against the selective thalamic loss and extracellular glutamate did not rise before convulsions in one careful study ([PMID 9454622](https://pubmed.ncbi.nlm.nih.gov/9454622/)), while an earlier study found MK-801 protective ([PMID 1970604](https://pubmed.ncbi.nlm.nih.gov/1970604/)).

**And HD's energy failure has a shape that would fit.** A systematic review of HD brain energetics concludes that electron transport chain compromise is *not* the earliest change; rather, glucose uptake is compromised, flux through the pentose phosphate pathway may fall, limiting NADPH and glutathione for antioxidant defence, and oxidative damage to key glycolytic and TCA cycle enzymes further restricts production, so basal needs can be met but excess demand cannot ([PMID 29125492](https://pubmed.ncbi.nlm.nih.gov/29125492/)). Thiamine-dependent enzymes, pyruvate dehydrogenase and alpha-ketoglutarate dehydrogenase, sit exactly at that chokepoint.

## The problem, stated plainly

**Nothing in this corpus measures thiamine status, or thiamine-dependent enzyme activity, in HD.** Eighty-seven papers, seven of which mention HD, and every one of those names it in passing. The HD content is one energetics review. The thiamine literature here is Wernicke's encephalopathy, Korsakoff psychosis, SLC19A3 disease in humans, Alaskan huskies and Yorkshire terriers, and thiamine in Alzheimer's.

**The regions do not match.** Thiamine deficiency kills thalamus, mammillary bodies, pons and cerebellum. HD kills striatum. BTBGD does hit the caudate and putamen, but through a transporter defect rather than dietary lack, which is a different lesion. A thiamine hypothesis for HD therefore cannot lean on the anatomy of deficiency states; it has to rest on enzyme-level demand in a cell that is already short of substrate.

**Alzheimer's is the nearer precedent, and it is only suggestive.** Thiamine levels and thiamine-dependent enzyme activity are reduced in Alzheimer's brain and peripheral tissue, the reductions correlate with dementia rating scales, and oral thiamine derivatives have shown cognitive improvement in small trials ([PMID 22218733](https://pubmed.ncbi.nlm.nih.gov/22218733/), [PMID 22982063](https://pubmed.ncbi.nlm.nih.gov/22982063/)). Nobody appears to have asked the same question in HD.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **This is a measurement question before it is a treatment question.** Has anyone measured alpha-ketoglutarate dehydrogenase or pyruvate dehydrogenase activity, or thiamine pyrophosphate levels, in HD brain or blood? Alzheimer's has that data and HD apparently does not, which is a gap worth stating publicly even if the answer turns out to be no deficit.
2. **Keep the claim modest and specific.** The defensible version is "a thiamine-dependent enzyme bottleneck is plausible in HD and unmeasured", not "a vitamin may treat HD". The second is the kind of sentence that discredits a hub like ours.
3. **Use BTBGD as the comparison case on the site.** It is a genuinely hopeful, well-documented example of a reversible basal ganglia disease, which suits how this project frames things, and it carries the honest caveat that reversibility came from fixing transport, not from topping up a vitamin in an otherwise normal system.

## Honest limits of this write-up

I read abstracts, not full text. After loosening, this corpus is overwhelmingly about thiamine deficiency syndromes rather than HD, plus a tail of liver and veterinary work that I have not used. The claim that HD thiamine status is unmeasured is a claim about these 87 papers only, and it is exactly the sort of absence that a targeted search would be likely to overturn.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 23   # 87 papers, no model
```
Raw records, with both the original and loosened searches: `data/experiment_023_thiamine_biotin_tca_rescue_results.json` on branch `claude/exp012-inputs-1798330495`.
