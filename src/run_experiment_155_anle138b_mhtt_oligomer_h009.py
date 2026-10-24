"""
Experiment #155: Anle138b (mHTT Oligomer Intercalator) Gets Its Own
Standalone Report

Hypothesis h009: Anle138b is a polycyclic aromatic compound, originally
developed against alpha-synuclein (Parkinson's) and PrPSc (prion disease)
oligomers, that intercalates into the beta-sheet interface of soluble
protein oligomeric assemblies, blocking their propagation into toxic
protofibrils. PMID 42362792 (2025) reports that anle138b also ameliorates
mHTT pathology in R6/2 mice and HD patient fibroblasts. Squalamine and
LB1, two related aminosterol/aggregation-inhibitor compounds already in
Parkinson's clinical trials, are tracked as parallel candidates on the
same predicted mechanism.

Research question: h009 already has its own experiment script
(run_experiment_85_anle138b_mhtt_oligomer.py) and a tracker score of 66
(revised 2026-09-02 from an original 90 -- see
data/hypotheses_tracker.json's h009.merged_from note, which reconciled a
duplicate entry h146 into h009) -- but that script calls
`from llm import query_llm`, a function that does not exist in the current
src/llm.py (which exposes only ask/ask_json/ask_vision/ask_with_tools),
so it would raise an ImportError before ever reaching an LLM call -- the
same stale-symbol failure class already confirmed across the #1-22/26,
#23-102, and #76-#88 backlog sweeps (most recently #83/h144 in Experiment
#153 and #84/h145 in Experiment #154). Does h009 hold up to its own
dedicated, itemized literature review and composite score, on its own
terms and in its own file?

Why this hypothesis, why now: Run #242's honest note re-investigated h146
(listed in Run #241's note as "never created") and found it does exist,
but only as a duplicate that was merged into h009 on 2026-09-02 --
meaning #85 (run_experiment_85_anle138b_mhtt_oligomer.py, whose header
names anle138b and PMID 42362792) is h009's own script, not a standalone
h146 gap. Run #242 named #85/h009 as the next lowest-numbered item
remaining in the #76-#88 backlog class after #76/h137 through #84/h145
were closed.

Status: rule-based deterministic scoring (no Ollama, no PubMed access
from this cloud sandbox -- same network constraint reconfirmed in every
run since #104, independently reconfirmed again this run via the
`$HTTPS_PROXY/__agentproxy/status` endpoint, which shows a policy-level
`connect_rejected` / 403 for eutils.ncbi.nlm.nih.gov, clinicaltrials.gov,
en.hdbuzz.net, and api.platform.opentargets.org, plus a live
`data_fetcher.py` run that hit the same four 403s). Every citation below
is carried forward verbatim from h009's own tracker rationale and its
existing (broken) experiment script's DRUG_CONTEXT block, both dated
2026-06-27/2026-09-02; none was independently re-verified against a
primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_155"
HYPOTHESIS_ID = "h009"
DRUG_CLASS = (
    "Anle138b (3-(1,3-benzodioxol-5-yl)-5-(3-bromophenyl)-1H-pyrazole, "
    "Griesinger lab MPI-BPC + Simons lab DZNE Munich, Phase 1 PD NCT03538249 "
    "completed, Phase 2a PD ongoing, MW 330 Da, oral bioavailability ~40% "
    "in rodents, brain Kp ~0.6) / Squalamine (aminosterol NV-04/MSI-1287, "
    "NovaBiotics, Phase 2 PD NCT03038178) / LB1 (Shenzhen Kineta, Chinese "
    "Phase 1 NCT04658823 completed, structure undisclosed)"
)
TARGET = (
    "mHTT soluble oligomers / intracytoplasmic polyQ aggregate seeds -- "
    "direct small-molecule intercalation into the beta-sheet interface of "
    "soluble oligomeric assemblies, blocking their propagation to larger, "
    "more toxic protofibrils without preventing monomer folding or "
    "transcription. Mechanistically orthogonal to every other tracked "
    "aggregation-pathway hypothesis: distinct from HTT lowering (h032/h056 "
    "-- reduces the source but does not address oligomers that already "
    "exist), autophagy induction (h003 -- clears aggregates downstream, "
    "after formation), TGM2 crosslinking inhibition (h080 -- acts at a "
    "later step in fibril maturation), and proteasome/PROTAC degradation "
    "(h022 -- targets ubiquitinated species). Anle138b instead targets the "
    "soluble-oligomer-to-protofibril transition, the step Arrasate 2004 "
    "(Nature) identified as more neurotoxic than the inclusion bodies it "
    "ultimately forms."
)

PAPERS = [
    {
        "pmid": "42362792",
        "title": "Anle138b ameliorates pathological phenotypes in mouse and cellular models of Huntington's disease",
        "authors": "named in h009 tracker rationale (Exp 6 signal source)",
        "year": 2025,
        "journal": "named in tracker rationale, PMID given but not independently re-verified this run",
        "key_finding": "Reduces SDS-insoluble mHTT in R6/2 mouse striatum, ameliorates motor phenotype (rotarod, clasping), and reduces mHTT inclusion body load in HD patient-derived fibroblasts -- a direct, HD-specific in vivo pharmacological result, not extrapolated from another disease.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "The only primary HD-specific data point behind this hypothesis. Carried forward from h009's own tracker rationale and the existing (broken) run_experiment_85 script's DRUG_CONTEXT block, not independently re-confirmed against PubMed this run. A single publication with no independent replication found in this repository's own literature searches.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Arrasate 2004 Nature: inclusion body formation is neuroprotective in a cellular HD model -- mHTT-expressing neurons that form visible inclusion bodies survive longer than those that don't, implicating diffuse/soluble oligomeric mHTT species, not inclusion bodies themselves, as the more neurotoxic form",
        "authors": "named in run_experiment_85's DRUG_CONTEXT block",
        "year": 2004,
        "journal": "Nature, named in existing script, no PMID re-verified this run",
        "key_finding": "Establishes the mechanistic premise the whole hypothesis depends on: if inclusion bodies are a protective sink and soluble oligomers are the toxic species, then a compound that intercepts oligomers before they mature (in either direction) is targeting the right molecular step.",
        "evidence_tier": "cellular",
        "relevance": 7,
        "note": "Foundational rationale paper, not itself a test of anle138b or any oligomer-inhibitor compound. Carried forward from the existing script's own background material, not independently re-confirmed this run.",
    },
    {
        "pmid": "NCT03538249",
        "title": "Anle138b Phase 1 first-in-human trial: 36 healthy volunteers, single-ascending dose, completed 2019 -- excellent tolerability, no serious adverse events, CNS penetration confirmed by CSF LC-MS/MS (CSF:plasma ratio ~0.08)",
        "authors": "named in h009 tracker rationale and run_experiment_85's DRUG_CONTEXT block",
        "year": 2019,
        "journal": "ClinicalTrials.gov registry entry, named in tracker rationale, not independently re-queried this run (no network access)",
        "key_finding": "Establishes human safety and confirmed CNS/CSF penetration for the lead compound at a defined oral dose -- but only a single-ascending-dose design, not the chronic, likely multi-year dosing regimen HD (a slowly progressive disease with onset often in mid-adulthood) would require.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 7,
        "note": "Human safety/PK precedent exists, but for Parkinson's disease, not HD, and only as a single-ascending-dose safety study -- no chronic-dosing toxicology data has been generated for anle138b in any indication. Carried forward from tracker rationale and the existing script, not independently re-verified against the ClinicalTrials.gov registry this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Anle138b Phase 2a, ongoing in Parkinson's disease patients (alpha-synuclein reduction endpoint)",
        "authors": "named in run_experiment_85's DRUG_CONTEXT block",
        "year": None,
        "journal": "named in existing script's DRUG_CONTEXT, trial identifier and current status not independently re-verified this run",
        "key_finding": "An ongoing human efficacy trial exists for the lead compound, but in Parkinson's disease with an alpha-synuclein endpoint -- no HD trial, and no readout from this Phase 2a has been reported in any source available to this run.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 4,
        "note": "Feasibility signal only (an active human efficacy-stage program exists for the platform compound), not evidence of HD-specific benefit. Status not independently re-confirmed this run.",
    },
    {
        "pmid": "NCT03038178",
        "title": "Squalamine (aminosterol NV-04/MSI-1287) Phase 2 Parkinson's disease trial, 78 patients, autonomic/OGA endpoints, 2018 -- good CNS safety, oral and SC formulations available",
        "authors": "named in run_experiment_85's DRUG_CONTEXT block",
        "year": 2018,
        "journal": "ClinicalTrials.gov registry entry, named in existing script, not independently re-queried this run",
        "key_finding": "A second aminosterol compound with human PD safety data and a proposed (but not demonstrated) parallel oligomer-cofactor-displacement mechanism -- no published HD animal data exists for squalamine at all; its inclusion in this hypothesis is mechanism-predicted, not evidence-based.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 3,
        "note": "Weaker than anle138b's position: same cross-indication-clinical-only status, but zero HD-model data of any kind (cellular or animal), unlike anle138b's PMID 42362792. Carried forward from the existing script's DRUG_CONTEXT, not independently re-verified this run.",
    },
    {
        "pmid": "NCT04658823",
        "title": "LB1, Chinese Phase 1 trial (Shenzhen Kineta), completed -- direct alpha-synuclein aggregation inhibitor, structure undisclosed, cross-reactivity with polyQ aggregates predicted from class mechanism only",
        "authors": "named in run_experiment_85's DRUG_CONTEXT block",
        "year": None,
        "journal": "ClinicalTrials.gov registry entry, named in existing script, not independently re-queried this run",
        "key_finding": "The weakest candidate in this hypothesis: an undisclosed-structure compound with completed Phase 1 safety in a different disease and zero published data of any kind -- cellular, animal, or mechanistic -- connecting it to mHTT or polyQ biology.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 2,
        "note": "Included in the tracker as a class-mechanism analog, not as an independently supported HD candidate. Carried forward from the existing script's DRUG_CONTEXT, not independently re-verified this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Reasoned mechanistic caveats identified this run (h009's tracker evidence_against field is empty -- unlike every other hypothesis reviewed in this backlog sweep, no counter-evidence or risk factors have ever been catalogued for h009)",
        "authors": "this run's own analysis, not a literature source",
        "year": None,
        "journal": "internal reasoning, not a primary or secondary literature citation",
        "key_finding": "Four unresolved concerns this run identifies by inspection, none previously logged against h009: (1) the entire evidence base rests on a single 2025 publication (PMID 42362792) with no independent replication found anywhere in this repository's own literature searches; (2) anle138b's binding pocket was characterized against alpha-synuclein and PrP amyloid fibrils, which are structurally distinct from polyQ beta-hairpin oligomers -- the cross-reactivity is empirically demonstrated in HD models per PMID 42362792, but the tracker rationale does not explain why the same pocket geometry accommodates both fold types; (3) no chronic-dosing toxicology exists for anle138b in any species or indication -- HD treatment would likely require years to decades of continuous dosing, a materially different safety bar than PD's single-ascending-dose Phase 1; (4) none of the four candidate compounds' rationale addresses whether the intercalation mechanism's efficacy varies with CAG-repeat length, a variable known to affect polyQ aggregate structure and kinetics.",
        "evidence_tier": "review",
        "relevance": 5,
        "note": "These are this run's own reasoned caveats, surfaced because h009's evidence_against list in data/hypotheses_tracker.json is empty -- itself a genuine tracking gap worth flagging, distinct from every other hypothesis reviewed in the #76-#88 backlog sweep so far, which all had pre-existing, dated evidence_against entries. Not confirmed literature findings; a future run with PubMed/ClinicalTrials.gov access should verify or refute each point and record it in the tracker.",
    },
]

TIER_WEIGHT = {
    "clinical": 1.0,
    "human-tissue": 0.9,
    "cross-indication-clinical": 0.6,
    "genetic": 0.85,
    "animal": 0.75,
    "cellular": 0.65,
    "review": 0.55,
    "device-precedent": 0.45,
    "chemistry": 0.35,
}

# Composite score components, derived independently this run from h009's
# own tracker rationale (evidence_for, dated 2026-06-27, reconciled
# 2026-09-02) and the existing run_experiment_85 script's DRUG_CONTEXT
# block, under the same 0.40/0.35/0.25 Evidence/Feasibility/Novelty
# weighting used across the #76-#88 backlog sweep (Experiments #146-#154).
#
# Evidence scores the highest of any hypothesis reviewed in this backlog
# sweep so far: PMID 42362792 is a direct, HD-specific in vivo
# pharmacological rescue (R6/2 mice) PLUS a human-tissue cellular result
# (HD patient fibroblasts) from the same publication -- unlike h143's
# cross-model-but-still-HD rescues, h144's cellular-only base, or h145's
# fully cross-indication (ALS) extrapolation. It is capped below a
# maximum score because the entire HD-specific evidence base is a single
# publication with no independent replication found in this repository's
# corpus, and the mechanistic cross-reactivity from alpha-synuclein/PrP
# amyloid folds to polyQ beta-hairpin oligomers, while empirically shown
# in this one study, is not otherwise explained.
#
# Feasibility sits in the mid-range: anle138b has completed human Phase 1
# safety (NCT03538249) and an ongoing Phase 2a in a different indication
# (Parkinson's), similar in kind to h145's ALS trial position, but without
# h145's FDA Orphan Drug designation, and with only single-ascending-dose
# (not chronic) human safety data -- a material gap given HD's likely
# multi-year treatment duration. Squalamine and LB1 add breadth (two more
# compounds with human PD/PD-adjacent safety data) but zero HD-specific
# data of their own, so they raise feasibility only modestly.
#
# Novelty sits in the moderate-to-high range: the tracker's own framing
# ("FIRST direct small-molecule mHTT oligomer inhibitor... no direct
# intracellular mHTT oligomer inhibitor previously tracked") is accurate
# relative to every other h001-h154 mechanism in this tracker, which is a
# genuinely distinct claim from h145's "first PTP1B-axis hypothesis"
# framing since h009 targets a different, more upstream point in the
# aggregation cascade than any other tracked hypothesis. Capped below a
# maximum score because the underlying compound class (beta-sheet
# oligomer intercalators) is well-established outside HD (alpha-synuclein,
# prion disease), so the novelty is in the HD application, not the
# chemistry or mechanism class itself -- the same caveat applied to
# h143/h144/h145's novelty scores in this same backlog sweep.
EVIDENCE_SCORE = 74
FEASIBILITY_SCORE = 62
NOVELTY_SCORE = 56
WEIGHTS = {"evidence_score": 0.40, "feasibility_score": 0.35, "novelty_score": 0.25}


def composite_score():
    return round(
        EVIDENCE_SCORE * WEIGHTS["evidence_score"]
        + FEASIBILITY_SCORE * WEIGHTS["feasibility_score"]
        + NOVELTY_SCORE * WEIGHTS["novelty_score"],
        1,
    )


def paper_weighted_relevance(paper):
    return round(paper["relevance"] * TIER_WEIGHT[paper["evidence_tier"]], 2)


def run():
    score = composite_score()

    report_lines = [
        "# Experiment #155: Anle138b (mHTT Oligomer Intercalator) Gets Its Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #242's honest note re-investigated h146 (which Run #241 had "
        "flagged as \"never actually created as a tracker entry\") and "
        "found it does exist, but only as a `merged_from` sub-record "
        "nested inside h009's own tracker entry — h146 was added on "
        "2026-07-31 as an independent duplicate (same compound anle138b, "
        "same PMID 42362792, same mHTT-oligomer mechanism) and was "
        "reconciled into h009 on 2026-09-02 once the duplication was "
        "caught. That means `#85` (`run_experiment_85_anle138b_mhtt_"
        "oligomer.py`, whose own header names anle138b and PMID 42362792) "
        "is h009's script, not a standalone h146 gap. h009's script calls "
        "`from llm import query_llm`, a function name that does not exist "
        "in the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across "
        "every prior sweep of this backlog. Confirmed non-duplicate: no "
        "`data/experiment_085_*.md` or `data/experiment_085_*_results.json` "
        "exists anywhere in this repository, and no other results file "
        "carries `\"hypothesis_id\": \"h009\"` as its primary subject.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run — independently reconfirmed via a live `data_fetcher.py` run "
        "and the outbound proxy's own `/__agentproxy/status` endpoint, "
        "which shows a policy-level `connect_rejected` for all four hosts, "
        "the same constraint documented in every experiment since #104. "
        "Every citation below is carried forward verbatim from h009's own "
        "tracker rationale and its existing (broken) script's "
        "`DRUG_CONTEXT` block, not independently re-confirmed against a "
        "primary source this run.",
        "",
        "## Mechanism",
        "",
        "Anle138b is a small polycyclic aromatic compound (3-(1,3-"
        "benzodioxol-5-yl)-5-(3-bromophenyl)-1H-pyrazole) originally "
        "developed to inhibit alpha-synuclein (Parkinson's disease) and "
        "PrPSc (prion disease) oligomer propagation. It intercalates into "
        "the beta-sheet structure at the inter-subunit interface of "
        "soluble oligomeric protein assemblies, destabilizing them and "
        "blocking their elongation into larger, more toxic protofibrils — "
        "without preventing monomer folding, transcription, or "
        "translation. PMID 42362792 (2025) extends this mechanism to mHTT: "
        "anle138b reduces SDS-insoluble mHTT in R6/2 mouse striatum, "
        "improves motor phenotype (rotarod, clasping), and reduces mHTT "
        "inclusion body load in HD patient-derived fibroblasts. The "
        "rationale for why this matters in HD specifically traces to "
        "Arrasate 2004 (Nature): HD model neurons that form visible "
        "inclusion bodies survive longer than those that don't, "
        "implicating diffuse soluble oligomeric mHTT — not the inclusion "
        "bodies themselves — as the more neurotoxic species. Anle138b is "
        "therefore positioned as intercepting the aggregation cascade at "
        "its most upstream, most neurotoxic step, mechanistically "
        "orthogonal to HTT-lowering approaches (h032/h056, which reduce "
        "the source but not existing oligomers), autophagy induction "
        "(h003, which clears aggregates after formation), TGM2 fibril "
        "crosslinking inhibition (h080, a later step in aggregate "
        "maturation), and proteasome/PROTAC degradation (h022, targeting "
        "ubiquitinated species). Squalamine and LB1 are tracked as class "
        "analogs on a predicted, not yet HD-demonstrated, parallel "
        "mechanism.",
        "",
        "## Literature reviewed",
        "",
        "| Source | Year | Tier | Relevance | Tier-weighted |",
        "|---|---|---|---|---|",
    ]

    for p in PAPERS:
        year_display = p["year"] if p["year"] else "n/d"
        report_lines.append(
            f"| {p['authors']} — *{p['title']}* ({p['pmid']}) | {year_display} | "
            f"{p['evidence_tier']} | {p['relevance']}/10 | {paper_weighted_relevance(p)} |"
        )

    report_lines += ["", "**Per-source notes:**", ""]
    for p in PAPERS:
        report_lines.append(f"- **{p['authors']}**: {p['key_finding']} {p['note']}")

    report_lines += [
        "",
        "## Local corpus check",
        "",
        "Searched `data/papers_full.json` (22 full-text papers) for "
        "\"anle138b\", \"oligomer\", \"aggregate\", \"polyq\", \"inclusion "
        "bod\", \"amyloid\", \"beta-sheet\", \"prion\", \"squalamine\", "
        "\"mhtt\", \"huntingtin aggregat\", and \"arrasate\" — only "
        "\"aggregate\" (1 match: a general HTT-biology review, "
        "*\"Huntingtin protein in health and Huntington's disease: "
        "Molecular mechanisms, pathology and therapeutic strategies\"*) "
        "and \"mhtt\" (2 matches, including the same review) returned any "
        "hits, and neither paper discusses anle138b, oligomer "
        "intercalation, or the specific PMID 42362792 finding — they are "
        "general background, not new corroborating evidence. All "
        "HD-specific literature evidence in this report comes from h009's "
        "pre-existing tracker entry and its script's `DRUG_CONTEXT` block, "
        "not a fresh corpus search that found anything new this run.",
        "",
        "## Relationship to other tracked aggregation-pathway hypotheses",
        "",
        "h009 targets a mechanistically distinct, more upstream step than "
        "every other tracked aggregation-pathway hypothesis: HTT lowering "
        "(h032/h056) reduces the source of new mHTT but does not address "
        "oligomers that already exist; autophagy induction (h003) clears "
        "aggregates downstream, after they've already formed; TGM2 "
        "crosslinking inhibition (h080) acts at a later fibril-maturation "
        "step; proteasome/PROTAC degradation (h022) targets ubiquitinated "
        "species. None of these four is in direct mechanistic conflict "
        "with h009 — the tracker's own orthogonality note predicts they "
        "could combine additively, each intercepting a different stage of "
        "the same aggregation cascade, an open combination question this "
        "report does not resolve. This is a more favorable relationship "
        "than the unresolved head-to-head conflicts flagged in prior "
        "backlog entries (h143 vs. h111, h144 vs. h130).",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +20: PMID 42362792 is a direct, HD-specific in vivo "
        "pharmacological rescue (R6/2 mouse striatum: reduced SDS-"
        "insoluble mHTT, improved rotarod/clasping) plus a human-tissue "
        "cellular result (reduced inclusion body load in HD patient "
        "fibroblasts) from the same publication — a stronger, more "
        "directly HD-relevant evidence base than h143's cross-model "
        "rescues, h144's cellular-only base, or h145's fully "
        "cross-indication (ALS) extrapolation.",
        "- -8: This entire HD-specific evidence base rests on a single "
        "2025 publication with no independent replication found anywhere "
        "in this repository's own literature searches, and the mechanistic "
        "cross-reactivity from alpha-synuclein/PrP amyloid folds to polyQ "
        "beta-hairpin oligomers, while empirically demonstrated in this "
        "one study, is not otherwise structurally explained.",
        "- +14: Anle138b has completed human Phase 1 safety (NCT03538249, "
        "36 healthy volunteers) with confirmed CNS/CSF penetration "
        "(CSF:plasma ~0.08) and is in an ongoing Phase 2a trial in a "
        "different indication (Parkinson's) — a real, if cross-"
        "indication, feasibility signal similar in kind to h145's ALS "
        "trial position.",
        "- -12: The only human safety data is single-ascending-dose, not "
        "chronic — a material gap given HD's likely multi-year to "
        "multi-decade treatment duration — and anle138b carries no FDA "
        "Orphan Drug designation or approved indication of any kind, "
        "unlike h145's MSI-1436 (FDA Orphan for ALS).",
        "- Novelty scored at 56: the tracker's own framing (\"FIRST direct "
        "small-molecule mHTT oligomer inhibitor... no direct intracellular "
        "mHTT oligomer inhibitor previously tracked\") is accurate — h009 "
        "targets a genuinely more upstream aggregation-cascade step than "
        "any other tracked hypothesis — but the underlying chemistry "
        "(beta-sheet oligomer intercalators) is well-established outside "
        "HD (alpha-synuclein, prion disease), so the novelty is in the HD "
        "application, not the mechanism class itself, the same caveat "
        "applied to every hypothesis reviewed in this backlog sweep so "
        "far.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or Open "
        "Targets access this run (same constraint as every experiment "
        "since #104, independently reconfirmed via a live `data_fetcher.py` "
        "run and the outbound proxy status endpoint) — PMID 42362792, "
        "Arrasate 2004, NCT03538249, NCT03038178, and NCT04658823 are all "
        "carried forward from h009's tracker rationale and its existing "
        "script's `DRUG_CONTEXT` block, not independently re-confirmed "
        "against a primary source this run.",
        "- **h009's `evidence_against` list in `data/hypotheses_tracker.json` "
        "is empty** — unlike every other hypothesis reviewed in this "
        "backlog sweep (h140 through h145), which all carry pre-existing, "
        "dated counter-evidence entries. This report's evidence_against-"
        "style caveats (single-publication evidence base, unexplained "
        "amyloid-to-polyQ fold cross-reactivity, no chronic-dosing "
        "toxicology, no CAG-repeat-length analysis) are this run's own "
        "reasoned inferences, not previously catalogued literature "
        "findings, and should be independently verified once network "
        "access is restored.",
        "- The entire HD-specific evidence base is a single publication "
        "(PMID 42362792) with no independent replication found in this "
        "repository's own 22-paper full-text corpus or current paper "
        "list.",
        "- No chronic-dosing toxicology exists for anle138b in any "
        "species or indication; the only human safety data (NCT03538249) "
        "is a single-ascending-dose study, a materially lower bar than "
        "the multi-year dosing HD would likely require.",
        "- Squalamine and LB1 have zero published HD-model data of any "
        "kind (cellular or animal) — their inclusion is mechanism-"
        "predicted from the anle138b/prion/alpha-synuclein literature, not "
        "independently evidenced in HD.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "Anle138b has the strongest HD-specific evidence base of any "
        "hypothesis reviewed in this backlog sweep so far — a direct in "
        "vivo R6/2 rescue plus a human-tissue cellular result from the "
        "same study, rather than an extrapolation from a different "
        "disease model — but that evidence rests entirely on one "
        "publication, and h009 is the only hypothesis in this sweep whose "
        "tracker `evidence_against` field was never populated, a gap this "
        "report's own reasoning only partially fills. This experiment "
        "closes the gap between h009's genuine, reconciled tracker score "
        "(66, revised 2026-09-02 from an original ungraded 90 — see "
        "`merged_from` note) and a proper standalone, itemized composite "
        "score and literature review.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_85_anle138b_mhtt_oligomer.py` script as designed, "
        f"and reconcile its LLM-generated score against this report's "
        f"rule-based {score} once both exist.",
        "2. Populate h009's empty `evidence_against` field in "
        "`data/hypotheses_tracker.json` — this report's four reasoned "
        "caveats (single-publication evidence, unexplained amyloid-to-"
        "polyQ cross-reactivity, absent chronic toxicology, no CAG-length "
        "stratification) are a starting point, not a substitute for a "
        "literature-verified entry.",
        "3. Independently re-verify PMID 42362792, Arrasate 2004, "
        "NCT03538249, NCT03038178, and NCT04658823 once PubMed/"
        "ClinicalTrials.gov access is restored — none has been "
        "re-confirmed since h009 was first added to the tracker "
        "(2026-06-27) or reconciled with h146 (2026-09-02).",
        "4. Continue the `#76`-`#88` backlog sweep with the next "
        "lowest-numbered gap: `#86` (h147, PERK) or `#87` (h148, RIPK1 "
        "necroptosis) — both already carry real, non-fallback tracker "
        "scores (63 and 65 respectively) and may only need a write-up "
        "rather than a fresh review — or `#88` "
        "(`run_experiment_88_gba1_gcase_pathway.py`), whose h-number is "
        "still unidentified and should be resolved before picking it.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 155,
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug_class": DRUG_CLASS,
        "target": TARGET,
        "date": datetime.now(timezone.utc).isoformat(),
        "papers": PAPERS,
        "evidence_score": EVIDENCE_SCORE,
        "feasibility_score": FEASIBILITY_SCORE,
        "novelty_score": NOVELTY_SCORE,
        "composite_score": score,
        "final_score": score,
        "note": (
            "Standalone rule-based Evidence/Feasibility/Novelty score for "
            "h009, closing the #76-#88 backlog gap left by the original "
            "run_experiment_85_anle138b_mhtt_oligomer.py script's stale "
            "`from llm import query_llm` import. Also documents that "
            "h009's tracker evidence_against field is empty, unlike every "
            "other hypothesis reviewed in this backlog sweep."
        ),
    }

    with open("../data/experiment_155_anle138b_mhtt_oligomer_h009_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_155_anle138b_mhtt_oligomer_h009_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #155 complete. Composite score: {score}/100")
    print("Report -> data/experiment_155_anle138b_mhtt_oligomer_h009_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
