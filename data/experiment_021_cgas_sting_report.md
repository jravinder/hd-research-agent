# Experiment 21: cGAS-STING in HD, where the DNA repair modifiers and the immune response meet

**Date:** December 27, 2026
**Corpus:** 78 PubMed records, 2015 to 2026, gathered on 26 December 2026 by `src/gather_experiment_inputs.py`. This experiment's original searches returned eight papers, so they were loosened into their component concepts; both sets of strings are stored in the results file.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

cGAS-STING is the cell's sensor for DNA in the wrong place. The experiment asks whether it is active in HD and whether blocking it is a plausible intervention.

## What the corpus supports

**cGAS is up in HD and drives both inflammation and autophagy.** In HD striatal cells, cGAS protein and activity are increased, read out as phosphorylated STING and phosphorylated TBK1, along with the cGAS-dependent inflammatory genes Ccl5 and Cxcl10. Depleting cGAS reduced inflammatory gene expression and the autophagy upregulation; reinstating it brought both back. Neurons derived from human HD embryonic stem cells contain numerous micronuclei, which are a known cGAS trigger ([PMID 32581130](https://pubmed.ncbi.nlm.nih.gov/32581130/)).

**And there is a mechanism connecting it to the part of HD biology we already care most about.** Wild-type huntingtin interacts with exonuclease 1 and with MutL-alpha (MLH1-PMS2), suppressing DNA end resection and stabilising MLH1. Mutant huntingtin interacts far less with either, so MLH1 is rapidly degraded and DNA excision becomes hyperactive, producing severe DNA damage and cytosolic DNA, which activates cGAS-STING and causes apoptosis ([PMID 38498709](https://pubmed.ncbi.nlm.nih.gov/38498709/)).

That matters because MLH1 and the mismatch repair machinery are where HD's genetic modifiers of age at onset live, and somatic CAG expansion is the mechanism our own hub has covered most. This paper puts the DNA repair story and the neuroinflammation story on the same axis: the repair machinery's failure is what feeds the immune sensor.

**cGAS-STING inhibitors are an active chemical class.** The experiment's search for H-151, amlexanox, STING and TBK1 inhibitors returned a live medicinal-chemistry literature, and reviews place the pathway across neurodegenerative diseases generally ([PMID 39490400](https://pubmed.ncbi.nlm.nih.gov/39490400/)).

## Where this is still early, stated plainly

**There is no in vivo HD experiment here.** The HD evidence is a striatal cell line, human stem cell-derived neurons and biochemistry. No paper in this corpus gives a STING or cGAS inhibitor to an HD mouse and measures anything. That is a conspicuous and very testable gap, given the compounds exist.

**The direction of benefit is genuinely uncertain, because cGAS also drives autophagy.** In the same HD cells, depleting cGAS suppressed the upregulation of autophagy ([PMID 32581130](https://pubmed.ncbi.nlm.nih.gov/32581130/)). Autophagy is how cells clear mutant huntingtin, and raising it is the goal of several other HD programmes. So inhibiting cGAS might reduce inflammation and simultaneously remove a clearance response the neuron is mounting. Nothing here resolves which effect dominates, and it is the question that decides whether this target helps or harms.

**Blocking the sensor does not fix the cause.** If mutant huntingtin is producing cytosolic DNA through MLH1 degradation and runaway excision, then cGAS-STING is the alarm, not the fire. Silencing an alarm is a legitimate symptomatic strategy, but the upstream node in that paper is the repair machinery, which is already an HD drug target in its own right.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **This is the clearest "someone should just run the experiment" item in the set.** H-151 or an equivalent STING inhibitor in R6/2 or Q175, with motor, cognitive and huntingtin aggregate readouts. The compounds, the models and the hypothesis all exist, and the result would be informative either way.
2. **Measure autophagy alongside inflammation in that experiment, not afterwards.** The corpus already predicts the two will move in opposite directions, so a study that only reports cytokines would mislead us.
3. **Link this to the somatic expansion work already on the hub.** The MLH1 result gives a mechanistic reason why mismatch repair modifiers matter beyond repeat length, and our claim tree currently treats repeat instability and neuroinflammation as separate branches.

## Honest limits of this write-up

I read abstracts, not full text. Both key HD papers are single studies and neither has a replication in this corpus. Because the searches were loosened, much of the corpus is about cGAS-STING in cancer, ageing and other neurodegenerative diseases, and I have not used those. My reading that the alarm-versus-fire framing argues against the target is an argument, not a finding; a symptomatic anti-inflammatory benefit would still be worth having.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 21   # 78 papers, no model
```
Raw records, with both the original and loosened searches: `data/experiment_021_cgas_sting_innate_immunity_results.json` on branch `claude/exp012-inputs-1798330495`.
