# Experiment 18: GLP-1 receptor agonists in HD, and the weight-loss problem nobody raises

**Date:** December 27, 2026
**Corpus:** 41 PubMed records, 2011 to 2027, every one with a full abstract, gathered on 26 December 2026 by `src/gather_experiment_inputs.py` from the experiment's own eight searches.
**Who read them:** Claude, from the abstracts. No local or hosted model scored these papers. The score changes this reading argued for were applied by hand afterwards, on 27 December 2026, and are listed in each hypothesis's own evidence.
**For education only. Not medical advice.**

## The question

GLP-1 receptor agonists are the most enthusiastically repurposed drug class in neurology right now, and HD appears in the list of target diseases in review after review. The experiment asks what evidence actually exists for HD specifically, as opposed to for neurodegeneration in general.

## What the corpus supports

**The best clinical result in this class is real, and it is in Parkinson's.** LIXIPARK randomised 156 people with early Parkinson's to lixisenatide or placebo for 12 months. MDS-UPDRS part III changed by -0.04 points on drug against 3.04 points of worsening on placebo, a 3.08 point difference, 95 percent CI 0.86 to 5.30, p = 0.007 ([PMID 38598572](https://pubmed.ncbi.nlm.nih.gov/38598572/)). That is a genuine positive phase 2 on a disease-progression endpoint, which is rare.

**There is a consistent mechanistic story.** GLP-1 receptors are expressed across motor and cognitive brain regions, mapped in a reporter mouse rather than inferred from binding studies alone ([PMID 32170734](https://pubmed.ncbi.nlm.nih.gov/32170734/)), and agonists raise BDNF through cAMP, PKA and CREB, engage PI3K and Akt, and suppress NLRP3 inflammasome activation in microglia ([PMID 42311464](https://pubmed.ncbi.nlm.nih.gov/42311464/)). Notably, that is the same cAMP-to-CREB axis that experiment 17 finds broken in HD striatum.

**Two papers test it in HD, and both are encouraging as far as they go.** Liraglutide restored insulin sensitivity in neuronal cells overexpressing mutant huntingtin, raised endogenous antioxidant gene expression, stimulated autophagy through AMPK, and reduced huntingtin aggregate accumulation ([PMID 30149534](https://pubmed.ncbi.nlm.nih.gov/30149534/)). In R6/2 mice, liraglutide with or without ghrelin normalised glucose homeostasis ([PMID 29895889](https://pubmed.ncbi.nlm.nih.gov/29895889/)).

## Where the HD case is weaker than the reviews imply, stated plainly

**Twelve of the 41 papers mention HD. Every one of those but two is a review that names it in a list.** The primary HD evidence in this entire corpus is one in vitro study and one two-week mouse study. The 2027 review in the corpus still describes HD trial data as sparse ([PMID 43025540](https://pubmed.ncbi.nlm.nih.gov/43025540/)), which matches what I can see.

**The R6/2 result is thinner than it sounds.** The two-week study normalised glucose features without substantially changing body weight or body composition, and liraglutide alone actually lowered brain cortical active GLP-1 and IGF-1 while raising ADP. The authors' own conclusion is that the findings "encourage further studies", and the abstract reports no motor benefit ([PMID 29895889](https://pubmed.ncbi.nlm.nih.gov/29895889/)).

**The epidemiology and the randomised evidence disagree.** A propensity-matched cohort of over five million obese patients found lower risks of Alzheimer's, Lewy body and vascular dementia on GLP-1 agonists ([PMID 39486172](https://pubmed.ncbi.nlm.nih.gov/39486172/)). A network meta-analysis of 22 randomised trials and 138,282 participants found no significant preventive effect for GLP-1 agonists on any neurodegenerative condition, HD included; only dapagliflozin, an SGLT2 inhibitor, reached significance, and only for Parkinson's ([PMID 40189519](https://pubmed.ncbi.nlm.nih.gov/40189519/)). Cohort studies of this class carry obvious confounding by who gets prescribed them.

**And HD is not a disease of excess weight.** This is the thing none of the twelve reviews raises. People with HD lose weight involuntarily, and lower body mass is associated with faster progression; R6/2 mice are a weight-loss model. The defining pharmacology of this drug class is appetite suppression and weight loss, with nausea in 46 percent and vomiting in 13 percent of LIXIPARK participants. The one HD mouse study in the corpus co-administered ghrelin, an appetite-stimulating hormone, which reads as an implicit acknowledgement of exactly this problem.

## Three things worth doing with this

Ideas drawn from the reading, not validated claims. Where one of them moved a score, the move is recorded on that hypothesis with its evidence.

1. **Score this hypothesis down unless the weight question is answered.** Any HD proposal for this class has to say what happens to body weight in a population that is already losing it. That is a tractable question, not a vague risk: it can be read off existing R6/2 and Q175 studies if anyone measured it.
2. **The receptor-agonist framing may be the wrong one for HD.** What the mechanism papers say is being gained is cAMP to CREB signalling and BDNF. Experiment 17 in this same set finds that axis broken in HD striatum, with PDE10A inhibitors reaching it directly and without appetite effects. If the target is CREB output, a GLP-1 agonist is an indirect and metabolically costly way to get there.
3. **Watch dapagliflozin instead.** The one agent with a significant randomised signal in this corpus is an SGLT2 inhibitor, not a GLP-1 agonist, and no one in these 41 papers has looked at that class in HD at all.

## Honest limits of this write-up

I read abstracts, not full text. This corpus is dominated by reviews, roughly half of it, which inflates how much evidence appears to exist; several of the primary papers it did return are about alcohol and cocaine seeking rather than neurodegeneration, and I have not used those. The statement about weight loss in HD and its link to progression is background knowledge, not something these 41 papers establish, and it needs a citation from the HD literature before publication. Whether the R6/2 study measured motor outcomes at all cannot be settled from its abstract.

## Reproduce it

```bash
python3 src/gather_experiment_inputs.py --experiment 18   # 41 papers, no model
```
Raw records: `data/experiment_018_glp1r_neurodegeneration_results.json` on branch `claude/exp012-inputs-1798330495`.
