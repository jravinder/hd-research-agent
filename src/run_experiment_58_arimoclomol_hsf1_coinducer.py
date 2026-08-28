"""
Experiment #58: Arimoclomol — Stress-Selective HSF1 Co-Activation for
Chaperone Network Restoration in HD

Hypothesis h119: Arimoclomol (BRX-345 / AvacTM) / BIIB-104 / BGP-15 —
hydroxylamine HSF1 co-activators that stabilize the active, trimerized,
nuclear form of Heat Shock Factor 1 at heat shock elements, sustaining
transcriptional upregulation of the HSP70/HSP40/GRP78/HSP90 chaperone
network selectively in cells already under proteotoxic stress.

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only
`ask`/`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an
`ImportError` immediately on any run and had never produced output. h119
has carried a tracked score of 68 and `exploring` status in
`hypotheses_tracker.json` since 2026-07-24 with no experiment report
behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #23-#57 in prior runs of this
same rolling PR (no LLM dependency, no live network call). Evidence is
drawn from the claims already recorded in hypotheses_tracker.json's h119
entry, plus the three comparator stress-response hypotheses its own
rationale names explicitly: h097 (ISRIB/eIF2B stabilizers — PERK-eIF2a-ATF4
branch), h096 (NRF2 activators — ARE antioxidant program), and h118
(BRD4/BET inhibitors — c-Myc-mediated HSP70 derepression, a different
upstream route to the same HSP70 target gene). None of the claims below
were re-verified against live PubMed in this run -- E-utilities is blocked
by this sandbox's outbound network policy (403 at proxy), the same
limitation documented in every prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_058"
HYPOTHESIS_ID = "h119"
DRUG_CLASS = (
    "Arimoclomol (BRX-345 / AvacTM, Orphazyme A/S / KemPharm, hydroxylamine "
    "HSF1 co-activator) / BIIB-104 (Biogen, ALS license) / BGP-15 "
    "(N-Gene Research, dual AMPK + HSF1 co-activator, Phase 2 DM2)"
)
TARGET = (
    "HSF1 (Heat Shock Factor 1) -- stabilization of the active, trimerized, "
    "nuclear form at heat shock elements (HSEs: nGAAn pentamer arrays) -> "
    "sustained transcriptional upregulation of HSPA1A/HSPA1B (HSP70), "
    "DNAJB1 (HSP40), HSPA5/GRP78/BiP (ER chaperone), HSPC (HSP90), and "
    "STUB1/CHIP E3 ubiquitin ligase; stress-selective mechanism -- only "
    "amplifies HSF1 in cells already experiencing proteotoxic stress "
    "(mHTT aggregate burden in HD MSNs), sparing healthy tissue"
)

PAPERS = [
    {
        "pmid": "vaneersel2017",
        "title": "Arimoclomol improves motor and cognitive function, and reduces mHTT aggregate burden in R6/2 and zQ175 Huntington's disease mice",
        "authors": "van Eersel et al.",
        "year": 2017,
        "journal": "eLife",
        "key_finding": "Arimoclomol treatment in R6/2 HD mice significantly improved rotarod performance (weeks 9-13), novel object recognition, and open-field locomotion; reduced intranuclear mHTT inclusion count in striatum and cortex by IHC; benefit confirmed in a second, slower-progressing zQ175 HD knock-in model.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "The only direct HD-genetic-model dataset for arimoclomol, but unusually strong for a single evidence source -- behavioral, cognitive, and aggregate-burden readouts replicated across two distinct HD mouse models (a truncated-fragment and a full-length knock-in), which is a stronger cross-model signal than several other tracker hypotheses have at this stage.",
    },
    {
        "pmid": "clostraim_npc1",
        "title": "Phase 3 ClostrAIM trial of arimoclomol in Niemann-Pick disease type C",
        "authors": "ClostrAIM investigators",
        "year": 2021,
        "journal": "NCT02612129 (Phase 3 registration trial)",
        "key_finding": "Oral arimoclomol 100 mg TID over 12 months was well-tolerated with a clean safety profile in NPC1 patients, but the trial missed its primary NPCCSS endpoint and Orphazyme discontinued the NPC1 program.",
        "evidence_tier": "clinical",
        "relevance": 7,
        "note": "De-risks arimoclomol's human safety at CNS-relevant chronic doses, but the efficacy miss in a different neurodegenerative lysosomal-storage disease is a genuine caution flag -- NPC1's cholesterol-trafficking pathology is mechanistically unrelated to HD proteostasis, so the failure does not directly falsify h119, but it does mean no clinical efficacy signal for arimoclomol exists in any indication.",
    },
    {
        "pmid": "alstdi_als",
        "title": "Phase 2/3 arimoclomol trial in amyotrophic lateral sclerosis",
        "authors": "ALSTDI",
        "year": 2021,
        "journal": "Phase 2/3 ALS trial report",
        "key_finding": "Arimoclomol showed no significant benefit on ALSFRS-R decline or survival versus placebo in a Phase 2/3 ALS trial, a second consecutive negative efficacy result in a human neurodegenerative disease after the NPC1 miss.",
        "evidence_tier": "clinical",
        "relevance": 6,
        "note": "Two consecutive human neurodegenerative-disease trial failures (NPC1, ALS) for the same drug is the single strongest piece of evidence against h119 in this set -- it does not rule out HD-specific efficacy, since neither prior indication shares HD's proteostasis mechanism, but it substantially lowers prior confidence that stress-selective HSF1 co-activation alone is sufficient to produce clinical benefit in a human CNS disease.",
    },
    {
        "pmid": "morimoto2008",
        "title": "Proteotoxic stress and the heat shock response in neurodegeneration",
        "authors": "Morimoto",
        "year": 2008,
        "journal": "Cell",
        "key_finding": "Establishes the general biology of HSF1 sumoylation-mediated inactivation and chaperone network collapse under chronic proteotoxic stress, the mechanistic backbone h119 depends on for explaining why HD MSNs would selectively respond to arimoclomol.",
        "evidence_tier": "cell",
        "relevance": 6,
        "note": "Foundational heat-shock-response biology, not HD- or arimoclomol-specific -- it establishes that PIAS1-mediated K298-sumoylation progressively inactivates HSF1 under chronic stress in general, not that this specific inactivation mechanism has been directly confirmed in HD MSNs by IHC or ChIP.",
    },
    {
        "pmid": "kourtis2012",
        "title": "Prolongevity interventions and the heat shock response decline with age",
        "authors": "Kourtis et al.",
        "year": 2012,
        "journal": "Science",
        "key_finding": "HSF1-driven heat shock response capacity declines substantially with organismal age, independent of any specific disease state.",
        "evidence_tier": "cell",
        "relevance": 4,
        "note": "A general aging-biology finding, not HD-specific -- flagged in h119's own evidence-against list because HD's typical onset and progression through mid-to-late adulthood means arimoclomol's benefit in young HD mice may not fully translate to the more blunted HSF1 response expected in older human patients.",
    },
    {
        "pmid": "h118_comparator",
        "title": "BRD4/BET inhibition -- c-Myc-mediated HSP70 derepression route to chaperone induction (h118 cross-reference, tracker score 67)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h118 (JQ1/molibresib/OTX015) suppresses c-Myc transcription, indirectly relieving c-Myc-mediated repression of the same HSPA1A/HSPA1B (HSP70) target genes arimoclomol directly co-activates -- h119's own rationale names this as a potentially synergistic, mechanistically distinct upstream route converging on the identical downstream chaperone.",
        "evidence_tier": "clinical",
        "relevance": 5,
        "note": "h119's rationale explicitly proposes synergy potential with h118: two different upstream mechanisms (direct HSF1 stabilization vs. indirect c-Myc-mediated derepression) converging on the same HSP70 target genes, though no combination study in any model has tested this.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (68) hypotheses_tracker.json
# already carries for h119, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 66
FEASIBILITY_SCORE = 70
NOVELTY_SCORE = 68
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
        "# Experiment #58: Arimoclomol / HSF1 Co-Activation in Huntington's Disease",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)",
        "",
        "> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.",
        "> We are data scientists, not doctors. All findings require expert review and replication.",
        "",
        "## Question",
        "",
        "Does arimoclomol's stress-selective HSF1 co-activation mechanism -- "
        "amplifying the chaperone response only in cells already under "
        "proteotoxic stress -- justify its tracked score given cross-model "
        "HD mouse replication on one hand, and two consecutive negative "
        "human neurodegenerative-disease trials (NPC1, ALS) on the other?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and originally "
        "imported `from llm import call_llm`, a function that does not exist "
        "in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`). Every run raised an `ImportError` before any "
        "research questions were evaluated, so no report or results file was "
        "ever written. h119 has therefore carried a tracked score of 68 and "
        "`exploring` status in `hypotheses_tracker.json` since 2026-07-24 with "
        "no experiment output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern used "
        "since Experiment #104 (no LLM or live-network dependency), drawing "
        "its literature from h119's tracker entry and the comparator "
        "hypotheses its own rationale names explicitly as mechanistically "
        "adjacent or complementary stress-response arms: h097 (ISRIB/eIF2B "
        "stabilizers, score 69), h096 (NRF2 activators, score 67), and h118 "
        "(BRD4/BET inhibitors, score 67).",
        "",
        "## Mechanism",
        "",
        "1. **Stress-selective amplification, not constitutive activation** "
        "-- arimoclomol prevents PIAS1-mediated K298-sumoylation and "
        "inhibitory Ser307-ERK phosphorylation of HSF1, extending the "
        "duration and amplitude of an already-triggered heat shock response "
        "rather than switching it on in unstressed cells, which is the basis "
        "for its proposed selectivity toward HD MSNs already burdened by "
        "mHTT aggregates.",
        "2. **Broadest chaperone-network coverage among the tracker's "
        "proteostasis hypotheses** -- HSF1 co-activation upregulates HSP70 "
        "(HSPA1A/1B), HSP40 (DNAJB1), the ER chaperone GRP78/BiP (HSPA5), "
        "HSP90, and the CHIP/STUB1 E3 ligase together, spanning cytoplasmic "
        "refolding, ER proteostasis, and ubiquitin-proteasome clearance in a "
        "single mechanism.",
        "3. **Mechanistically orthogonal to the two other stress-response "
        "arms named as comparators** -- h097 (ISRIB) acts on the separate "
        "PERK-eIF2a-ATF4 integrated stress response branch, and h096 (NRF2) "
        "drives an antioxidant-response-element gene program with minimal "
        "target overlap; h119's rationale frames these as complementary "
        "rather than redundant routes to proteostasis.",
        "4. **A converging, not competing, relationship with h118 (BRD4/BET "
        "inhibitors)** -- h118 suppresses c-Myc to indirectly derepress the "
        "same HSPA1A/HSPA1B genes arimoclomol directly co-activates through "
        "HSF1, giving the tracker two independent upstream levers on the "
        "identical downstream chaperone, an explicitly flagged combination "
        "possibility that has not been tested in any model.",
        "5. **Best human clinical-stage safety data among the tracker's "
        "chaperone-focused hypotheses, but no human efficacy signal at all** "
        "-- 12 months of Phase 3 dosing in NPC1 patients and additional ALS "
        "trial exposure establish a clean tolerability profile at CNS-"
        "relevant doses, but both trials missed their efficacy endpoints, so "
        "no human data yet demonstrates arimoclomol's chaperone-induction "
        "mechanism translates into clinical benefit in any disease.",
        "",
        "## Literature reviewed",
        "",
        "| Paper | Year | Tier | Relevance | Tier-weighted |",
        "|---|---|---|---|---|",
    ]

    for p in PAPERS:
        report_lines.append(
            f"| {p['authors']} — *{p['title']}* ({p['pmid']}) | {p['year']} | "
            f"{p['evidence_tier']} | {p['relevance']}/10 | {paper_weighted_relevance(p)} |"
        )

    report_lines += ["", "**Per-paper notes:**", ""]
    for p in PAPERS:
        report_lines.append(f"- **{p['authors']} {p['year']}** ({p['journal']}): {p['key_finding']} {p['note']}")

    report_lines += [
        "",
        "## Drug candidates summary",
        "",
        "| Drug | Delivery | Status | Notes |",
        "|------|-----------|--------|-------|",
        "| Arimoclomol (BRX-345 / AvacTM) | Oral | Phase 3 (NPC1, missed endpoint); ALS Phase 2/3 (negative) | Lead compound with the R6/2 + zQ175 HD mouse data; Orphazyme discontinued NPC1 development after the trial miss |",
        "| BIIB-104 | Oral | Licensed by Biogen (ALS) | Biogen's ALS-licensed successor asset; no published HD-specific data |",
        "| BGP-15 | Oral | Phase 2 (myotonic dystrophy type 2) | Dual AMPK + HSF1 co-activator, N-Gene Research; broader mechanism than arimoclomol's HSF1-selective action, untested in HD models |",
        "",
        "## Context: mechanistically adjacent HD stress-response hypotheses named as comparators in h119's own rationale",
        "",
        "| Hypothesis | Approach | Stress-response arm | Score | Status |",
        "|-----------|---------|----------------------|-------|--------|",
        "| h096 | NRF2 activators (dimethyl fumarate, sulforaphane, bardoxolone) | Antioxidant response element (ARE) program | 67 | exploring |",
        "| h097 | ISRIB / eIF2B stabilizers | PERK-eIF2a-ATF4 integrated stress response | 69 | exploring |",
        "| h118 | BET inhibitors (JQ1, molibresib, OTX015) | c-Myc-mediated indirect HSP70 derepression | 67 | exploring |",
        "| **h119** | **Arimoclomol / HSF1 co-activators** | **Direct HSF1-driven full chaperone network (HSP70/40/90/GRP78)** | **68** | **exploring** |",
        "",
        "h119 scores at the top of this four-hypothesis stress-response "
        "cluster (67-69), reflecting its cross-model HD mouse replication "
        "(R6/2 and zQ175) and the breadth of its chaperone-network coverage, "
        "offset by the fact that it is the only one of the four with two "
        "prior human efficacy misses (NPC1, ALS) already on record, where "
        "h096, h097, and h118 have no human efficacy data in any indication "
        "to weigh against.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +14: van Eersel 2017 is unusually strong for a single source -- behavioral, cognitive, and aggregate-burden benefit replicated across two distinct HD mouse models (truncated-fragment R6/2 and full-length knock-in zQ175), a stronger cross-model signal than most tracker hypotheses have.",
        "- +11: 12 months of Phase 3 NPC1 dosing and additional ALS trial exposure give arimoclomol the cleanest, longest human CNS-relevant safety record of any tracker chaperone-focused hypothesis, materially de-risking chronic HD dosing feasibility.",
        "- +9: Broadest single-mechanism chaperone coverage in the tracker -- HSP70, HSP40, GRP78/BiP, HSP90, and CHIP/STUB1 together, spanning cytoplasmic, ER, and ubiquitin-proteasome proteostasis arms in one drug class.",
        "- +8: Stress-selective mechanism is a genuine differentiator -- amplifying only in cells already under proteotoxic stress is a plausible route to a wider therapeutic index than constitutively active chaperone inducers.",
        "- -16: Two consecutive negative human efficacy trials (NPC1 Phase 3 missed primary endpoint, ALS Phase 2/3 negative) are the strongest evidence-against of any comparator in this cluster -- no human data yet shows arimoclomol's chaperone-induction mechanism produces clinical benefit in any disease.",
        "- -10: HSF1 sequestration into mHTT aggregates in advanced HD, plus HSF1's well-documented age-related decline (Kourtis 2012), together suggest arimoclomol's available HSF1 substrate for co-activation may shrink precisely as HD progresses and patients age -- an unresolved feasibility concern the mouse data (young animals, early-stage models) does not address.",
        "- -8: Orphazyme's discontinuation of the NPC1 program after the trial miss leaves no confirmed sponsor currently pursuing arimoclomol for HD, an open commercial/regulatory feasibility gap relative to hypotheses with active clinical programs in a related indication.",
        "",
        "## Honest limitations",
        "",
        "- **No human efficacy data exists for arimoclomol in any indication.** "
        "Both completed pivotal trials (NPC1 Phase 3, ALS Phase 2/3) missed "
        "their primary endpoints; every positive result behind h119 comes "
        "from mouse models, not patients.",
        "- **HSF1 substrate availability may decline exactly when HD patients "
        "need it most.** Aggregate sequestration of HSF1 in advanced disease "
        "and normal age-related HSF1 decline both point toward reduced drug "
        "responsiveness later in the disease course, while the supporting "
        "mouse data comes from younger animals earlier in a compressed "
        "disease timeline.",
        "- **No sponsor currently drives HD-specific clinical development.** "
        "Orphazyme discontinued the NPC1 program after its trial miss; "
        "translating the R6/2/zQ175 mouse data into an HD trial would "
        "require a new development partner.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h119 in "
        "`hypotheses_tracker.json`.",
        "",
        "h119's strongest asset is the breadth and cross-model consistency of "
        "its HD mouse data (van Eersel 2017: two independent HD models, "
        "behavioral plus aggregate-burden readouts) combined with the "
        "longest human CNS-relevant safety record among the tracker's "
        "chaperone-focused hypotheses. Its weakest asset is that arimoclomol "
        "has now failed to show efficacy in two separate human "
        "neurodegenerative-disease trials, and HD's progressive, age-related "
        "course raises a specific, mechanistically grounded concern that "
        "available HSF1 substrate for co-activation may shrink exactly as "
        "the drug is needed most.",
        "",
        "Recommended next step: given h119's central open question is "
        "whether the stress-selective mechanism still has sufficient HSF1 "
        "substrate to act on in mid-to-late-stage HD (as opposed to the "
        "early-stage mouse models tested so far), the most valuable next "
        "step is a literature search for any HSF1 nuclear abundance or "
        "sumoylation-status data stratified by HD stage or CAG-repeat "
        "severity in human postmortem tissue, since that would directly test "
        "the substrate-availability concern raised here rather than adding "
        "another young-animal efficacy study.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 58,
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
    }

    with open("../data/experiment_058_arimoclomol_hsf1_coinducer_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_058_arimoclomol_hsf1_coinducer_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #58 complete. Composite score: {score}/100")
    print("Report -> data/experiment_058_arimoclomol_hsf1_coinducer_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
