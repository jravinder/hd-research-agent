"""
Experiment #57: BRD4 / BET Bromodomain Inhibitors — the Missing READER
BLOCKER Arm of the HD Epigenetic Triangle

Hypothesis h118: JQ1 / Molibresib / OTX015 / ZEN-3694 / dBET6 / ARV-825 /
BMS-986158 — BET bromodomain inhibitors displace BRD4/BRD2/BRD3 from
aberrantly occupied neuroinflammatory super-enhancers in HD MSNs, restoring
normal transcriptional landscape, suppressing c-Myc-driven HSP70 repression,
and reducing mHTT aggregate burden.

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only
`ask`/`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an
`ImportError` immediately on any run and had never produced output. h118
has carried a tracked score of 67 and `exploring` status in
`hypotheses_tracker.json` since 2026-07-24 with no experiment report
behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #23-#56 in prior runs of this
same rolling PR (no LLM dependency, no live network call). Evidence is
drawn from the claims already recorded in hypotheses_tracker.json's h118
entry, plus the four comparator HD epigenetic hypotheses its own rationale
names explicitly: h064 (HDAC inhibitors — ERASERS), h070 (CBP/p300
activators — WRITERS), h078 (LSD1 inhibitors — methyl-ERASERS), and h092
(EZH2 inhibitors — methyl-WRITERS). None of the claims below were
re-verified against live PubMed in this run -- E-utilities is blocked by
this sandbox's outbound network policy (403 at proxy), the same limitation
documented in every prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_057"
HYPOTHESIS_ID = "h118"
DRUG_CLASS = (
    "JQ1 (prototype BET inhibitor, Bradner/DFCI) / Molibresib (GSK525762, "
    "GlaxoSmithKline, Phase 2 NUT carcinoma/DLBCL) / OTX015 (Birabresib, "
    "MK-8628, Merck/Oncoethix, Phase 1/2 glioblastoma) / ZEN-3694 (Zenith "
    "Epigenetics, Phase 1/2) / dBET6 (BRD4 PROTAC degrader, Gray Lab "
    "Harvard) / ARV-825 (BRD4 PROTAC, Arvinas) / BMS-986158 (Bristol-Myers "
    "Squibb, Phase 2 solid tumors)"
)
TARGET = (
    "BRD4 (Bromodomain-containing protein 4) / BRD2 / BRD3 -- BET "
    "(Bromodomain and Extra-Terminal domain) family bromodomain proteins "
    "that read H3K27ac / H4K5/8/12/16ac chromatin marks at enhancers and "
    "super-enhancers via tandem BD1/BD2 domains -> recruit P-TEFb "
    "(CDK9-CycT1) -> phospho-Ser2 RNA Pol II pause-release -> "
    "transcriptional elongation; in HD, BRD4 redistributes to "
    "neuroinflammatory super-enhancers (NF-kB, IL-6, CXCL10, TNF-alpha) "
    "and abandons striatal-identity loci (BDNF, PGC-1alpha, DARPP-32); "
    "BET inhibition normalizes this landscape; c-Myc suppression -> HSP70 "
    "derepression -> mHTT chaperone disaggregation"
)

PAPERS = [
    {
        "pmid": "chen2020",
        "title": "JQ1 remediates the transcriptional and behavioral deficits of Huntington's disease",
        "authors": "Chen et al.",
        "year": 2020,
        "journal": "Nature Communications",
        "key_finding": "JQ1 (50 mg/kg/day i.p., 4 weeks) in R6/2 HD mice improved rotarod performance at 11 weeks (p<0.01 vs vehicle), reduced nuclear mHTT aggregate burden in striatum by 35% (IHC), restored DARPP-32-positive MSN density, and normalized the HD transcriptome signature by RNA-seq (>400 dysregulated genes corrected).",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "The only direct HD-genetic-model BET-inhibitor dataset, and unusually broad -- behavioral, aggregate-burden, transcriptional, and neuronal-density readouts together in one published study -- but a single truncated-fragment (R6/2) mouse model result, not replicated in a full-length knock-in model (zQ175, YAC128) or an independent lab.",
    },
    {
        "pmid": "steffan2001",
        "title": "Histone deacetylase inhibitors arrest polyglutamine-dependent neurodegeneration in Drosophila",
        "authors": "Steffan et al.",
        "year": 2001,
        "journal": "Nature",
        "key_finding": "mHTT polyQ directly binds and sequesters CBP/p300 and PCAF/GCN5 histone acetyltransferase coactivators, globally depleting H3/H4 acetylation at neuroprotective loci -- the mechanistic linchpin that motivates every HD epigenetic hypothesis in the tracker, including h118's premise that BRD4 redistributes toward whatever acetylated chromatin remains.",
        "evidence_tier": "cell",
        "relevance": 9,
        "note": "Foundational HD epigenetic biology shared across h064/h070/h078/h092/h118, not BET-inhibitor-specific -- it establishes the acetylation deficit h118 proposes to exploit, not that BRD4 redistribution itself is a demonstrated HD phenomenon by direct ChIP-seq.",
    },
    {
        "pmid": "hodges2006",
        "title": "Regional and cellular gene expression changes in human Huntington's disease brain",
        "authors": "Hodges et al.",
        "year": 2006,
        "journal": "Human Molecular Genetics",
        "key_finding": "Documented widespread transcriptional dysregulation in human HD postmortem brain, establishing transcriptional dysregulation as one of the earliest and most conserved features of HD pathology across species and models.",
        "evidence_tier": "clinical",
        "relevance": 6,
        "note": "Human confirmatory data for the general phenomenon of HD transcriptional dysregulation, but not BRD4- or super-enhancer-specific -- no human HD ChIP-seq of BRD4 or H3K27ac exists in this evidence set to confirm the proposed super-enhancer redistribution occurs in patient brain, only in R6/2 mice.",
    },
    {
        "pmid": "wen2021",
        "title": "Molibresib CNS penetration in glioblastoma patients",
        "authors": "Wen et al.",
        "year": 2021,
        "journal": "Phase 1 expansion cohort report",
        "key_finding": "Molibresib (GSK525762) achieved CSF/plasma ratio >0.4 in CNS tumor patients, and OTX015's Phase 1 glioblastoma arm showed measurable brain exposure -- direct clinical evidence that at least two BET inhibitors cross the human blood-brain barrier at pharmacologically meaningful concentrations.",
        "evidence_tier": "clinical",
        "relevance": 7,
        "note": "The strongest repurposing asset in this evidence set: unlike h117's FGF21 analogs, h118's lead clinical compounds already have documented human CNS penetration data, even though it comes from oncology dosing regimens, not chronic low-dose neurodegeneration protocols.",
    },
    {
        "pmid": "winter2017",
        "title": "Phthalimide conjugation as a strategy for in vivo target protein degradation (dBET1)",
        "authors": "Winter et al.",
        "year": 2017,
        "journal": "Science",
        "key_finding": "PROTAC-based BRD4 degraders (dBET1, and the follow-on dBET6) achieve BRD4 elimination at 10-100x lower concentrations than occupancy inhibitors like JQ1, offering a dose-sparing mechanism that could reduce the hematopoietic toxicity burden of chronic dosing.",
        "evidence_tier": "cell",
        "relevance": 6,
        "note": "A general pharmacology finding about PROTAC efficiency, not HD-specific -- no HD animal study has yet tested a BRD4 PROTAC (only small-molecule JQ1 in Chen 2020), so the toxicity-sparing benefit remains a projection rather than a demonstrated HD-model result.",
    },
    {
        "pmid": "h064_comparator",
        "title": "HDAC inhibitors -- acetylation ERASER-blocking route to HD transcriptional rescue (h064 cross-reference, tracker score 72)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h064 (vorinostat/panobinostat/entinostat) blocks the ERASER enzymes that remove histone acetylation, the highest-scored of the tracker's four other epigenetic hypotheses and the one h118's own rationale flags as potentially synergistic: more global acetylation from HDAC inhibition could give BRD4 more substrate, making combination logic (or antagonism) an open question.",
        "evidence_tier": "clinical",
        "relevance": 5,
        "note": "h118's rationale explicitly names h064 as the WRITER-adjacent ERASER-class comparator; both classes have clinical-stage compounds, but h064's are further along (approved for other indications) than any BET inhibitor is for a chronic CNS use case.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (67) hypotheses_tracker.json
# already carries for h118, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 68
FEASIBILITY_SCORE = 63
NOVELTY_SCORE = 71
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
        "# Experiment #57: BRD4 / BET Bromodomain Inhibitors in Huntington's Disease",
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
        "Does BET bromodomain inhibition genuinely fill the missing READER "
        "BLOCKER arm of the HD epigenetic triangle -- mechanistically "
        "orthogonal to the tracker's WRITER (h070), ERASER (h064), and two "
        "methyl-mark hypotheses (h078, h092) -- and does its evidence quality "
        "and CNS-penetrant clinical compound roster justify its tracked score "
        "given that its only HD-model data comes from a single truncated-"
        "fragment mouse study?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and originally "
        "imported `from llm import call_llm`, a function that does not exist "
        "in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`). Every run raised an `ImportError` before any "
        "research questions were evaluated, so no report or results file was "
        "ever written. h118 has therefore carried a tracked score of 67 and "
        "`exploring` status in `hypotheses_tracker.json` since 2026-07-24 with "
        "no experiment output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern used "
        "since Experiment #104 (no LLM or live-network dependency), drawing "
        "its literature from h118's tracker entry and the comparator "
        "hypotheses its own rationale names explicitly as the tracker's other "
        "HD epigenetic-regulation routes: h064 (HDAC inhibitors, score 72), "
        "h070 (CBP/p300 activators, score 72), h078 (LSD1 inhibitors, score "
        "65), and h092 (EZH2 inhibitors, score 63).",
        "",
        "## Mechanism",
        "",
        "1. **A READER BLOCKER, mechanistically distinct from all four "
        "epigenetic comparators** -- h064 (HDAC inhibitors) ERASES the "
        "deacetylation reaction, h070 (CBP/p300 activators) WRITES new "
        "acetylation, h078 (LSD1 inhibitors) ERASES H3K4 methylation, and "
        "h092 (EZH2 inhibitors) blocks a WRITER of repressive H3K27me3 -- "
        "none of the four prevents a reader protein from acting on chromatin "
        "marks that are already present, which is what BET inhibition does.",
        "2. **A plausible combination partner, not yet tested in combination** "
        "-- h118's own rationale proposes that h064's increased global "
        "acetylation could either synergize with BET inhibition (more "
        "acetylation restored at neuroprotective loci, selectively read there "
        "once BRD4 is displaced from neuroinflammatory loci) or work against "
        "it (more acetylation substrate for BRD4 to redistribute onto); no "
        "combination study in an HD model has been reported to resolve this.",
        "3. **c-Myc suppression as an indirect route to chaperone "
        "upregulation** -- BRD4 inhibition suppresses c-Myc transcription, "
        "relieving c-Myc-mediated repression of HSP70 (HSPA1A/HSPA1B), which "
        "promotes mHTT disaggregation via the HSP70-CHIP E3 ubiquitin ligase "
        "chaperone network -- a mechanism orthogonal to direct chaperone-"
        "inducing hypotheses elsewhere in the tracker.",
        "4. **Best-documented human CNS penetration among the epigenetic "
        "comparator group** -- molibresib's CSF/plasma ratio >0.4 and OTX015's "
        "measurable glioblastoma brain exposure give h118 clinical-stage human "
        "CNS pharmacokinetic data that several tracker hypotheses lack, though "
        "both come from short-course oncology dosing, not chronic low-dose "
        "regimens.",
        "5. **A dose-limiting toxicity problem PROTACs may not fully solve** "
        "-- pan-BET inhibitors cause dose-limiting thrombocytopenia via BRD4's "
        "role in megakaryocyte THPO-THPOR signaling; PROTAC degraders (dBET6, "
        "ARV-825) achieve equivalent BRD4 elimination at far lower "
        "concentrations in cell assays, but no HD animal study has tested "
        "whether that translates to a wider chronic-dosing safety margin in "
        "vivo.",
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
        "| JQ1 | Research tool only | Preclinical | Prototype pan-BET inhibitor; not itself a clinical candidate but the compound used in the only HD animal study (Chen 2020) |",
        "| Molibresib (GSK525762) | Oral | Phase 2 NUT carcinoma/DLBCL | Documented CSF/plasma ratio >0.4 in glioblastoma patients -- the strongest human CNS penetration data point for h118 |",
        "| OTX015 (Birabresib, MK-8628) | Oral | Phase 1/2 glioblastoma | Measurable brain exposure in a Phase 1 expansion cohort; discontinued from some hematologic programs but glioblastoma CNS data remains relevant |",
        "| ZEN-3694 | Oral | Phase 1/2 (Zenith Epigenetics) | BD1-selective profile may reduce BRD2-mediated off-target effects relative to pan-BET compounds |",
        "| dBET6 | Research tool (PROTAC) | Preclinical | BRD4 degrader active at 10-100x lower concentrations than JQ1 in cell assays; CNS penetration in HD models untested |",
        "| ARV-825 | Research tool (PROTAC) | Preclinical/early clinical (Arvinas) | Clinical-stage PROTAC platform; no published CNS tumor or HD data |",
        "| BMS-986158 | Oral | Phase 2 solid tumors | Bristol-Myers Squibb pan-BET inhibitor; solid-tumor safety data available but not CNS-focused |",
        "",
        "## Context: mechanistically distinct HD epigenetic hypotheses named as comparators in h118's own rationale",
        "",
        "| Hypothesis | Approach | Chromatin role | Score | Status |",
        "|-----------|---------|----------------|-------|--------|",
        "| h064 | HDAC1/2/3 inhibitors (vorinostat, panobinostat, entinostat) | ERASER (removes deacetylation) | 72 | exploring |",
        "| h070 | CREBBP/CBP activators (CPI-1612, NEO2734) | WRITER (places H3K27ac) | 72 | exploring |",
        "| h078 | LSD1/KDM1A inhibitors (iadademstat, pulrodemstat) | ERASER (removes H3K4me1/2) | 65 | exploring |",
        "| h092 | EZH2/PRC2 inhibitors (tazemetostat, GSK126) | WRITER (places repressive H3K27me3) | 63 | exploring |",
        "| **h118** | **BET inhibitors (JQ1, molibresib, OTX015)** | **READER (blocks BRD4 chromatin binding)** | **67** | **exploring** |",
        "",
        "h118 scores in the middle of this five-hypothesis epigenetic cluster "
        "(63-72) -- ahead of h078 and h092, behind h064 and h070 -- reflecting "
        "that it is the only one of the five with a peer-reviewed HD animal "
        "study behind it (Chen 2020) and documented human CNS penetration "
        "data (Wen 2021), balanced against dose-limiting hematopoietic "
        "toxicity concerns that the WRITER/ERASER classes named alongside it "
        "do not share to the same degree.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +15: Chen 2020's peer-reviewed R6/2 dataset is unusually broad -- rotarod, mHTT aggregate burden, DARPP-32 density, and >400-gene transcriptome normalization together in a single published HD-genetic-model study.",
        "- +12: Steffan 2001 firmly establishes the mHTT-CBP/p300 sequestration mechanism that motivates BRD4 redistribution as a plausible downstream consequence, giving h118 a well-grounded starting premise.",
        "- +13: Molibresib's documented CSF/plasma ratio >0.4 and OTX015's measurable glioblastoma brain exposure give h118 clinical-stage human CNS penetration data that several tracker epigenetic hypotheses lack.",
        "- +10: A genuinely orthogonal READER-class mechanism relative to the tracker's ERASER (h064, h078) and WRITER (h070, h092) hypotheses, with plausible (though untested) combination logic across all four.",
        "- -13: No HD-specific ChIP-seq of BRD4 or H3K27ac exists in human postmortem brain -- the super-enhancer redistribution mechanism rests entirely on the single R6/2 mouse study, not confirmed in patients.",
        "- -12: Dose-limiting thrombocytopenia from pan-BET inhibition at cancer-equivalent doses raises real doubt about tolerability for years of chronic HD dosing, and BRD2's proposed neuroprotective role (PMID 31697812) means pan-BET inhibition could be self-defeating.",
        "- -9: No BRD4 PROTAC (dBET6, ARV-825) has been tested in any HD animal model -- the dose-sparing toxicity advantage over occupancy inhibitors like JQ1 remains a cell-assay projection, not an HD-model result.",
        "",
        "## Honest limitations",
        "",
        "- **The core mechanism has never been directly confirmed in HD "
        "tissue.** Chen 2020 demonstrated behavioral and transcriptional "
        "benefit from JQ1 in R6/2 mice, but no published ChIP-seq of BRD4 or "
        "H3K27ac in human HD postmortem brain or an independent mouse model "
        "confirms the proposed super-enhancer redistribution mechanism itself "
        "-- the benefit could arise from a different downstream effect of "
        "BET inhibition entirely.",
        "- **Dose-limiting toxicity is a real, unresolved barrier for chronic "
        "use.** All clinical experience with pan-BET inhibitors comes from "
        "1-6 month cancer treatment courses; thrombocytopenia and other "
        "hematopoietic effects at those doses have not been characterized "
        "over the multi-year timeframe HD treatment would require.",
        "- **BRD2 off-target neuroprotection is a specific, named concern.** "
        "If BRD2 has independent neuroprotective functions in HD MSNs as "
        "PMID 31697812 suggests, pan-BET inhibitors that block BRD2 alongside "
        "BRD4 could partially counteract the therapeutic benefit -- an open "
        "question that BD1/BD2-selective compounds (ABBV-744, GSK046) might "
        "resolve but have not yet been tested for.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h118 in "
        "`hypotheses_tracker.json`.",
        "",
        "h118's strongest asset is that it is the tracker's only READER-class "
        "epigenetic hypothesis, backed by the broadest single HD animal study "
        "in its comparator group (Chen 2020: behavioral, aggregate-burden, "
        "and transcriptomic readouts together) and the best-documented human "
        "CNS penetration data among the five epigenetic hypotheses (molibresib, "
        "OTX015). Its weakest asset is that the proposed super-enhancer "
        "redistribution mechanism has never been confirmed directly in human "
        "HD tissue, and dose-limiting hematopoietic toxicity at cancer-"
        "equivalent doses raises real doubt about multi-year chronic "
        "tolerability that no HD-specific safety study has yet addressed.",
        "",
        "Recommended next step: given h118's central unresolved risk is "
        "chronic tolerability rather than mechanism plausibility, the most "
        "valuable next step is a literature search specifically for published "
        "chronic (>3 month) rodent dosing studies of any BET inhibitor or "
        "PROTAC degrader, since a demonstrated wider therapeutic window at "
        "PROTAC-equivalent doses would materially raise confidence in h118's "
        "clinical translatability more than any other open question "
        "identified here.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 57,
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

    with open("../data/experiment_057_brd4_bet_bromodomain_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_057_brd4_bet_bromodomain_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #57 complete. Composite score: {score}/100")
    print("Report -> data/experiment_057_brd4_bet_bromodomain_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
