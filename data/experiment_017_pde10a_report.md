# Experiment 17: PDE10A in Huntington's disease, a target that disappears as the disease advances

**Date:** December 27, 2026
**Corpus:** 20 PubMed records, 2006 to 2025, every one with a full abstract, gathered on 26 December 2026 by `src/gather_experiment_inputs.py` from the experiment's own eight searches.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

PDE10A sits almost exclusively in the striatal medium spiny neurons that HD destroys, and it degrades both cAMP and cGMP, the second messengers whose signalling mutant huntingtin disrupts. The experiment asks whether inhibiting it is a credible HD strategy, and what the human imaging data says about timing.

## What the corpus supports

**PDE10A loss is one of the earliest measurable things in HD, and it is measurable in living people.** In twelve premanifest gene carriers an estimated 25 years from predicted onset, striatal and pallidal PDE10A was already reduced while thalamic nuclei were increased, and the direction of change tracked the probability of symptomatic onset ([PMID 26198591](https://pubmed.ncbi.nlm.nih.gov/26198591/)). A 45-carrier cross-sectional study with an 18-month follow-up, and a separate one-year longitudinal cohort, both found striatal binding roughly halved against controls and declining further ([PMID 31967355](https://pubmed.ncbi.nlm.nih.gov/31967355/), [PMID 26802091](https://pubmed.ncbi.nlm.nih.gov/26802091/)). The same early fall shows up in R6/2 mice alongside a CB1 receptor decline ([PMID 25018107](https://pubmed.ncbi.nlm.nih.gov/25018107/)). As a progression biomarker this is as well supported as anything in the corpus.

**Unlike the kynurenine story, the mouse behaviour moved.** TAK-063, dosed orally from 4.5 weeks to 12 weeks in R6/2 mice, suppressed the BDNF reduction, protected against striatal neurodegeneration and improved behavioural deficits ([PMID 27811172](https://pubmed.ncbi.nlm.nih.gov/27811172/)). Papaverine, a less selective PDE10 inhibitor, improved spatial and recognition memory in R6/1 mice with increased GluA1 and CREB phosphorylation ([PMID 23576401](https://pubmed.ncbi.nlm.nih.gov/23576401/)). Sildenafil, hitting PDE5 rather than PDE10A, also rescued memory in R6/1 mice, where hippocampal cGMP was down threefold ([PMID 24040016](https://pubmed.ncbi.nlm.nih.gov/24040016/)). Three different cyclic-nucleotide interventions, three positive cognitive or striatal results.

**There is a coherent mechanism underneath it.** Mutant huntingtin represses PGC-1alpha transcription by binding its promoter and blocking the CREB and TAF4 pathway, PGC-1alpha knockout worsens HD knock-in mice, and delivering PGC-1alpha to the striatum is neuroprotective ([PMID 17018277](https://pubmed.ncbi.nlm.nih.gov/17018277/)). TORC1, which drives PGC-1alpha expression, is reduced in HD cells, three mouse models and post-mortem human striatum ([PMID 22589249](https://pubmed.ncbi.nlm.nih.gov/22589249/)). Raising cAMP signalling is therefore acting upstream of a documented transcriptional failure, not on a loosely associated pathway.

## The problem, stated plainly

**The target is being destroyed by the disease you want to treat.** PDE10A is a good progression biomarker precisely because its expression falls early and keeps falling. A drug whose mechanism is inhibiting that enzyme has less enzyme to inhibit every year. Nothing in this corpus addresses that directly, and no paper here reports a PDE10A inhibitor trial in HD at all, despite TAK-063 and MP-10 both having been carried through human programmes in schizophrenia ([PMID 26849714](https://pubmed.ncbi.nlm.nih.gov/26849714/)). The R6/2 study that worked dosed from 4.5 weeks of age, which is the mouse equivalent of treating before symptoms.

**The signalling picture is not simply "raise cAMP".** In R6/1 hippocampus, PKA signalling is already hyperactive before motor onset and that hyperactivity is itself what disrupts recognition and spatial memory ([PMID 21835884](https://pubmed.ncbi.nlm.nih.gov/21835884/)). So cAMP is too high in one compartment and its downstream transcriptional output too low in another, and a blunt increase could cut either way. The papers that worked raised CREB phosphorylation specifically, which is a narrower claim than raising cAMP.

**Balance between the two striatal pathways matters.** TAK-063 and MP-10 activate indirect-pathway neurons similarly, but MP-10 activates the direct pathway much more, and that difference comes from how fast the drug leaves the enzyme rather than from selectivity ([PMID 26849714](https://pubmed.ncbi.nlm.nih.gov/26849714/)). Since indirect-pathway neurons are the ones that die first in HD, off-rate may matter more than potency here.

## The warning that changes my reading

Experiment 22's corpus, searched for adenosine rather than for PDE10A, turned up something this experiment's own searches missed. De novo heterozygous mutations in PDE10A cause childhood-onset chorea with symmetrical bilateral striatal lesions on MRI. The substitutions sit in the regulatory GAF-B domain, do not change basal enzyme activity, and severely disrupt the stimulatory effect of cAMP on the catalytic domain ([PMID 27058447](https://pubmed.ncbi.nlm.nih.gov/27058447/)); a second paper describes further families with hyperkinetic movement disorders from PDE10A mutations and notes that the animal-model promise has not translated to human disease ([PMID 30951862](https://pubmed.ncbi.nlm.nih.gov/30951862/)).

So reducing effective PDE10A activity in humans produces chorea and striatal lesions, which is a fair description of HD's own phenotype. A drug that inhibits the same enzyme is doing pharmacologically what those mutations do genetically. That does not kill the idea, since the mutations are developmental, constitutive and complete while a drug is adult, titratable and partial, but it is the single most important thing to put in front of anyone proposing this target, and no paper in the PDE10A corpus raises it.

## Four things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Use the biomarker as the trial design, not just as a readout.** PDE10A PET already stratifies premanifest carriers 25 years out. A PDE10A inhibitor trial that enrols on residual striatal binding rather than on motor score is testing the drug where the target still exists.
2. **Ask whether a fast off-rate is the HD-relevant property.** The direct and indirect pathway balance argument was made for schizophrenia. In HD, where the indirect pathway goes first, it is a different and untested question.
3. **Look at CREB phosphorylation as the endpoint rather than cyclic nucleotide levels.** Hippocampal PKA is already too active while CREB output is too low, so the two are not the same lever, and the positive results in this corpus all moved CREB.
4. **Put the human mutation evidence next to any score this target gets.** A hypothesis page that cites the TAK-063 mouse result without the childhood chorea mutations is telling half the story.

## Honest limits of this write-up

I read abstracts, not full text. Twenty papers is a small corpus, and three of them are only loosely about PDE10A (two neurotrophin papers and a nanoparticle study arrived through the PGC-1alpha search); I have not treated those as PDE10A evidence. The claim that no HD trial of a PDE10A inhibitor exists is a claim about this corpus, not a search of trial registries, and should be checked against ClinicalTrials.gov before it is published. The mutation papers come from experiment 22's corpus rather than this one, and my reading of their direction, that effective PDE10A activity is reduced, is inferred from the abstracts' description of disrupted cAMP stimulation of the catalytic domain.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 17   # 20 papers, no model
```
Raw records: `data/experiment_017_pde10a_striatal_rescue_results.json` on branch `claude/exp012-inputs-1798330495`.
