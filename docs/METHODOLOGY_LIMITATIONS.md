# Methodology & Limitations

> This project's stated principle is to be **honest about AI limitations**. This
> page red-teams our own pipeline. If you take one thing from it: the scores and
> the tidy "unified cascade" are *hypothesis-generation aids*, not evidence. Read
> them as "worth a scientist's attention," never as "probably true."

## How the numbers are actually produced

Hypothesis scores are model-generated judgments, not measured probabilities.
Their inputs and generation settings vary by run. For example, EXP-009's
synthesis receives counts, up to 20 abbreviated model summaries, and earlier
experiments' conclusions. It does not receive every complete source paper.
EXP-010's hypothesis-generation call uses temperature 0.3, not 0.1.
The saved model tag `gemma4:latest` is not a pinned model artifact and does not
by itself establish parameter count, quantization or reproducibility.

The scores do not include:

- an ensemble-based uncertainty estimate,
- a distribution from repeated sampling,
- calibration against known-true outcomes,
- inter-rater agreement.

**Consequence:** the two-significant-figure precision is false precision. A "95"
and an "88" are not meaningfully distinguishable. Treat scores as coarse buckets
(strong / promising / early), which is why the site bins them that way.

## The five weaknesses that matter most

1. **"Convergence" is not full independence.** Our convergence metric counts how
   many experiments surfaced a drug. But experiments 6–10 draw from *overlapping*
   PubMed corpora in some runs, and later prompts incorporate earlier findings. So
   convergence partly measures **prompt momentum**, not independent rediscovery.
   The NAD+ result looks strong partly because Experiment #10 was explicitly
   designed to investigate NAD+ — that is confirmation, not replication.

2. **No domain-expert has reviewed any of this.** Zero hypotheses have been seen
   by an HD biologist. LLM "plausibility" correlates with *sounds mechanistically
   coherent* — precisely what language models produce fluently whether or not
   it's true.

3. **Model synthesis is not a methods audit.** A model can miss nuance and
   conflate mechanisms. These runs read abstracts and selected or truncated
   full text; their outputs do not establish study validity, adequate sample
   sizes or reproducibility. The saved model tag is insufficient to verify
   the exact model configuration used for a historical run.

4. **The pipeline is built to confirm, not to falsify.** Search queries are
   chosen to find support for a hypothesis; the model then finds it. There is no
   systematic search for disconfirming evidence. This is the opposite of how a
   hypothesis should be stress-tested.

5. **Citation integrity is not claim integrity.** Our citation validator confirms
   every cited PMID is a *real paper* (100% on current data). It does **not**
   verify that the paper actually supports the claim attached to it. A real
   citation can be attached to an unsupported statement.

## What clinical/funding grounding does and doesn't prove

Cross-referencing candidates against ClinicalTrials.gov and NIH funding is a
genuine reality check — but it proves humans *independently found the drug
interesting*, not that our *mechanistic rationale* is correct. Metformin scores
well and is in a real HD trial, yet our AI experiments never independently
derived it (convergence = 0); it was a human-seeded hypothesis. The evidence
brief is careful to separate "AI-converged" from "clinically-real" from
"single-axis" for exactly this reason — don't collapse them.

## The ceiling: what a funded HD-informatics team would do differently

This is the honest gap between what we built and best-practice:

- **Ensemble + calibration:** score with several models, report a distribution,
  and calibrate against a held-out set of known HD drug outcomes.
- **Blinded expert review** of a random sample of hypotheses, with measured
  agreement.
- **Explicit falsification:** for each hypothesis, run queries designed to *break*
  it, and report disconfirming evidence alongside supporting.
- **Claim-level provenance:** link each claim to the exact sentence(s) in the
  source paper, and verify entailment — not just that a PMID exists.
- **Statistical meta-analysis** where data allow, instead of narrative synthesis.
- **Pre-registration** of experiment questions to prevent post-hoc storytelling.

We do none of these yet. That is the real distance to travel, and naming it is
more useful than another confident-looking score.

## Bottom line

The Hub is a fast, cheap, transparent **triage and exploration** tool. Its value
is surfacing directions and letting anyone chat with real papers — not deciding
what is true. Every experiment page and hypothesis carries a disclaimer; this
page is the fuller version of it. We are data scientists, not doctors, and a
model synthesis is not a substitute for a lab.
