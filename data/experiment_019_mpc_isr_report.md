# Experiment 19: the mitochondrial pyruvate carrier and the stress response HD cannot decide about

**Date:** December 27, 2026
**Corpus:** 88 PubMed records, 1991 to 2026, gathered on 26 December 2026 by `src/gather_experiment_inputs.py`. This experiment's original searches returned four papers, so they were loosened into their component concepts; both sets of strings are stored in the results file.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

The mitochondrial pyruvate carrier controls what fuel the mitochondrion gets, and the integrated stress response decides whether a stressed cell keeps translating protein. The experiment asks whether throttling the first, to calm the second, helps in HD.

## What the corpus supports

**The specific HD experiment has been done, in cells, and it worked in the intended direction.** Cells expressing a mutant huntingtin N-terminal fragment showed reduced metabolic activity and ATP and increased integrated stress response activation; treatment with either of two MPC inhibitors, mitoglitazone or UK5099, attenuated that activation ([PMID 42165998](https://pubmed.ncbi.nlm.nih.gov/42165998/)). This is the most direct hit in the corpus, and it is from 2026.

**The same target has gone further in Parkinson's.** MSDC-0160, a specific MPC-targeting compound, protected mouse and human midbrain dopamine neurons against MPP+, protected an alpha-synuclein C. elegans model, and in MPTP-treated mice improved locomotor behaviour, increased nigral neuron survival, raised striatal dopamine and reduced neuroinflammation, with long-term dosing preserving motor function ([PMID 27928028](https://pubmed.ncbi.nlm.nih.gov/27928028/)). An in vivo precedent in a related disease, with a clinically advanced compound.

**And the PPAR-gamma side of the same drug class has HD data.** Rosiglitazone raised PPAR-gamma and its targets PGC-1alpha, NRF-1 and Tfam, improved mitochondrial function and reduced mutant huntingtin aggregates in mutant huntingtin-expressing N2A cells, following an earlier report that oral thiazolidinedione reduced aggregates in HD mouse cortex and striatum ([PMID 26362846](https://pubmed.ncbi.nlm.nih.gov/26362846/)). That connects directly to the PGC-1alpha repression documented in experiment 17.

**There is a developmental angle too.** In human cerebral organoids, a 70Q expansion disorganised neural progenitors, and the early signature was repression of CHCHD2, a transcription factor in the mitochondrial integrated stress response; overexpressing CHCHD2 reverted the abnormal mitochondrial dynamics ([PMID 39174523](https://pubmed.ncbi.nlm.nih.gov/39174523/)).

## The contradiction at the centre of this, stated plainly

**Half this corpus wants the integrated stress response turned down, and half wants it turned up.** The MPC paper's therapeutic claim is that it *attenuates* ISR activation in HD cells. But PromISR-6, a guanabenz analogue, selectively *activates* the ISR with sustained eIF2-alpha phosphorylation, and that reduced intracellular mutant huntingtin aggregates, an effect reversed by the ISR inhibitor ISRIB ([PMID 31313908](https://pubmed.ncbi.nlm.nih.gov/31313908/)). Polyglutamine-induced autophagy also requires PERK and eIF2-alpha phosphorylation, so blocking that arm blocks the clearance response ([PMID 16794605](https://pubmed.ncbi.nlm.nih.gov/16794605/)). In worms, inhibiting translation outright suppresses polyglutamine aggregation ([PMID 24153430](https://pubmed.ncbi.nlm.nih.gov/24153430/)).

The coherent reading is that reduced protein synthesis is protective because the cell stops making aggregation-prone protein, which means ISR activation is the helpful part and attenuating it may be the wrong move. The MPC paper measures ISR markers and proteostasis, not survival of neurons over time, so it does not settle this. Anyone scoring this hypothesis needs to pick a direction and say why; the literature currently supports both, which usually means the useful variable is dose, timing or cell type rather than direction.

**The HD evidence is still cellular.** No MPC inhibitor has been given to an HD animal in this corpus, and the HD rosiglitazone work is in a neuroblastoma line plus an earlier mouse aggregate result.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Score MPC inhibition as promising but directionally unresolved, and record the contradiction.** That is more useful to a reader than a number, and it is exactly the kind of conflict our hypothesis pages should be surfacing rather than averaging away.
2. **The obvious experiment is MSDC-0160 or mitoglitazone in an HD mouse.** The Parkinson's in vivo package exists, the HD cellular result exists, and nobody has joined them.
3. **Measure neuronal survival, not just ISR markers.** Given that ISR activation may be protective, a study reporting only that ISR activation went down could be reporting harm as if it were benefit.

## Honest limits of this write-up

I read abstracts, not full text. The ISR direction argument is my synthesis across papers that do not cite each other here, and none of them was designed to answer it. Because the searches were loosened, a large part of this corpus is about autophagy, prion disease, Rett syndrome, phenylketonuria and liver metabolism, and I have not used those. The thiazolidinedione class also carries known peripheral risks that nothing in this corpus addresses.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 19   # 88 papers, no model
```
Raw records, with both the original and loosened searches: `data/experiment_019_mpc_isr_results.json` on branch `claude/exp012-inputs-1798330495`.
