# How the accuracy audit works

Written and committed before the first sample was drawn, so the rules could not be bent to fit the results.

## The question

When the hub states something, does the source say so?

## What gets sampled

1. Take the site at one commit of `main`, the version that is live. Nothing is fixed first.
2. List every statement on every public page: each sentence, bullet and table cell of six words or more, plus the trial badge on each drug idea. Repeats count once.
3. Leave out text that is not ours to be right about: paper titles, trial titles, news headlines, quoted abstracts and social posts. Copying a title correctly is easy, and hundreds of them would flatter the result.
4. Leave out the legal pages, the error page and the live chat. Chat answers are written fresh each time and need their own test.
5. Sort each statement into one of four types with fixed rules in `scripts/accuracy_audit.py`:
   - **registry**: trials, regulators, companies, approvals
   - **literature**: cites a paper, or is offered as evidence for or against a drug idea
   - **records**: what our own runs did, such as how many papers were read
   - **synthesis**: our own reasoning, including the model's rationale for each idea and our reading of how a drug reaches the brain
6. Shuffle each type. The seed is the audited commit's own hash, so nobody chose it.
7. Work down each shuffled list until 50 statements of each type have been checked, 200 in all.

## What gets skipped, and why

A line is skipped only if no source could settle it. Every skip is published with its reason.

- `not_a_claim`: a label, menu text, a question, an instruction or a fragment
- `judgement`: a plan, a suggestion, a caution or a statement of what is unknown to us
- `repeat`: says the same thing as a statement already checked

A statement is never skipped because its source is hard to find.

## The two questions asked of each statement

**1. Does the cited source support it?** The cited source is one the reader can reach from the statement: a link or identifier in it, in the same paragraph or bullet, or in the source list of the same card. A named and findable study counts. For our own records it is the saved run file. An earlier experiment of ours is a source for what that experiment said, and never for a fact of biology.

- `supported`: the source says it
- `partly`: the core is there, but a number, a date, the strength of the claim or the model it was shown in is not
- `not_supported`: the source does not say it, or says otherwise
- `no_source`: the reader is given nothing to check it against

**2. Is it true, going by the best source we could find?** Asked of every statement, including the ones with no source of their own.

- `accurate`, `partly`, `inaccurate`
- `undetermined`: we looked and could not settle it

All 200 stay in the denominator for both questions. `partly`, `no_source` and `undetermined` never count as a pass.

Every verdict that rests on a source names that source, and the two verdicts that say the source carries the statement, `supported` and `partly`, carry a short quote out of it. `not_supported` names the source without a quote, because an absence cannot be quoted. `no_source` means the statement cites nothing and was judged against published knowledge, which the note has to carry instead. `verify` downloads the sources again and checks that each quote is really there.

## Limits

- The checker is Claude, an AI model. Claude also wrote or edited many of these pages, so this is a self-check and not an independent review. The Kosmos figures it invites comparison with came from outside scientists.
- 50 per type gives a margin of up to 14 points either way. The page prints the range beside every percentage.
- Some papers are open only as abstracts. A claim found in neither the abstract nor open full text is marked `undetermined` or `partly`.
- Drug idea scores, such as 80 out of 100, are not claims a source can settle, so the audit covers the reasoning beside a score and not the number.

## Run it again

```bash
python3 scripts/accuracy_audit.py sample --rev <commit> --per-type 50 --out data/accuracy_audit_002.json
# read each statement's source, fill in the verdicts
python3 scripts/accuracy_audit.py verify --run 2
python3 scripts/accuracy_audit.py report --run 2
python3 scripts/build_accuracy.py
```

## Runs so far

| Run | Revision | Frame | Accurate (weighted) | Cited source supports it |
|-----|----------|-------|---------------------|--------------------------|
| 1 | `d50c0c3` | 3,681 statements | 62% (54 to 69) | 34% |
| 2 | `4589d1e` | 3,692 statements | 70% (63 to 77) | 32% |

Both figures are a self-check by Claude, which wrote much of the text. Not every sampled
statement cites anything: 38 of run 2's 200 named no source a reader could reach, which counts
as a miss in the cited column, and 7 of those could not be judged true or false either. The two runs sampled
different statements and their ranges overlap, so the move from 62% to 70% is a reading, not
proof that the fixes caused it.

Run 2 was drawn after the ten statements run 1 found plainly wrong had been corrected and
after two recurring citation faults were fixed at their source: a drug code turned into a link
to a PubMed record that does not exist, and a card's source list labelled as though it cited
every line beneath it. The method did not change between the runs, and run 1's data file is
never edited.

Two things to keep in mind when reading the move. The samples are independent draws, so part
of any change is chance, and at 50 statements a kind that is about 14 points either way. And
the relabelled source lists do not flatter the source column: the rule has always counted a
source listed anywhere on the same card as one the reader can reach, so those statements
counted as citing something in both runs.
