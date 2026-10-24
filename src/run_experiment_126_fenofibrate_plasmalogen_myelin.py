"""
Experiment #126 -- Fenofibrate / Plasmalogen Restoration (Myelin Lipid
Pathway): The Only Uncovered Hypothesis Built On An Already-Approved Drug

Hypothesis h171: PMID 42550884 (Aug 2026, first lipidomic study of enriched
myelin extracts from HD white matter tracts) found altered plasmalogen
glycerophospholipid AND sphingolipid profiles in HD versus control donors.
Of the 21 tracked hypotheses with no dedicated experiment, h171 is the only
one whose drug options include a fully FDA-approved, generically available
compound (fenofibrate, a PPAR-alpha agonist approved for hypertriglyceridemia
since the 1990s) rather than a clinical-stage-only or preclinical-only
candidate -- the same "already-approved, CNS-relevant repurposing" priority
tier that selected miglustat (h169, Experiment #123) two runs ago.

Target: myelin glycerophospholipid/sphingolipid restoration in HD white
matter -- one of three tracked mechanisms addressing the same PMID 42550884
finding, compared here against h121 (clemastine, OPC-driven new-myelin
formation) and h169 (miglustat, sphingolipid synthesis inhibition,
Experiment #123).
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Fenofibrate -- PPAR-alpha-driven plasmalogen biosynthesis restoration (h171)",
        "drug": "Fenofibrate (Tricor/Lipofen, FDA-approved since the 1990s for hypertriglyceridemia) -- oral, generic, CNS-penetrant at high dose",
        "rationale": (
            "The only uncovered hypothesis whose lead compound is already "
            "fully FDA-approved for any indication, rather than clinical-"
            "stage-only or preclinical-only -- the same priority tier that "
            "selected miglustat (h169) in Experiment #123. Fenofibrate is a "
            "PPAR-alpha agonist that transcriptionally upregulates AGPS, "
            "GNPAT, and peroxisomal biogenesis genes, directly addressing "
            "the rate-limiting step in plasmalogen (PlsEt) synthesis rather "
            "than a downstream or parallel lipid pathway."
        ),
        "mechanism": (
            "PPAR-alpha activation induces peroxisomal AGPS/GNPAT expression, "
            "restoring plasmenyl-phosphatidylethanolamine synthesis -- the "
            "dominant glycerophospholipid class in myelin, reported altered "
            "in HD white matter (internal capsule, dorsomedial prefrontal "
            "cortex, corpus callosum) by PMID 42550884. Batyl alcohol "
            "(a direct plasmalogen precursor bypassing AGPS) and "
            "Plasmalogen-EE (an exogenous plasmalogen supplement with a "
            "completed Phase 1 trial in early Alzheimer's, Doheny Eye "
            "Institute) are tracked as alternative delivery routes within "
            "the same hypothesis, but fenofibrate is the only one with "
            "decades of independent human dosing safety data."
        ),
        "evidence_score": 34,
        "feasibility_score": 74,
        "novelty_score": 56,
        "scoring_notes": [
            "+18: Fenofibrate is fully FDA-approved (not just clinical-stage) with three decades of independent human safety data across a large hyperlipidemia patient population, the only such compound among all 21 uncovered hypotheses",
            "+10: PPAR-alpha agonism directly targets the rate-limiting synthesis step (AGPS/GNPAT), the most upstream intervention point of the three strategies compared here",
            "-24: Zero HD-specific or neurodegeneration-specific human trial data of any kind -- the motivating lipidomic finding (PMID 42550884) is brand new (Aug 2026) and the direction of causation (does restoring plasmalogen levels help, or is the deficit a downstream marker of white matter damage) is unconfirmed",
            "-14: CNS penetration is reported only 'at high dose' in existing pharmacokinetic data -- standard hyperlipidemia dosing may not achieve therapeutic brain exposure",
            "-8: No prior use of fenofibrate specifically for plasmalogen restoration in any neurodegenerative disease -- Batyl alcohol and Plasmalogen-EE have that precedent in Alzheimer's/Parkinson's models, fenofibrate does not",
        ],
    },
    {
        "id": "B",
        "name": "Clemastine / benztropine -- CHRM1 antagonism driving new OPC-derived remyelination (h121, comparator)",
        "drug": "Clemastine fumarate (Tavist, FDA-approved H1 antihistamine) / Benztropine mesylate (Cogentin, FDA-approved anticholinergic) -- oral, both generic, CNS-penetrant",
        "rationale": (
            "The already-tracked comparator addressing HD white matter "
            "pathology by driving formation of new, correctly-composed "
            "myelin via oligodendrocyte precursor cell (OPC) "
            "differentiation, rather than correcting the lipid composition "
            "of existing myelin (h171) or its sphingolipid synthesis "
            "pathway (h169)."
        ),
        "mechanism": (
            "CHRM1 (M1 muscarinic receptor) antagonism relieves a "
            "differentiation brake on OPCs, promoting their maturation "
            "into myelinating oligodendrocytes. Unlike fenofibrate's "
            "biosynthesis-restoration approach, this generates new myelin "
            "sheaths outright rather than repairing the lipid composition "
            "of existing ones -- a cell-biology intervention upstream of "
            "the specific lipid chemistry PMID 42550884 describes."
        ),
        "evidence_score": 48,
        "feasibility_score": 76,
        "novelty_score": 38,
        "scoring_notes": [
            "+22: Clemastine has a completed, positive human randomized trial in a different demyelinating disease (ReBUILD, Green et al. 2017 Lancet, n=50, MS) showing improved visual evoked potential latency -- the only strategy of the three with positive human remyelination trial data in any indication",
            "+12: Two independently FDA-approved, decades-generic, OTC-available compounds give redundant real-world safety data",
            "-16: Mechanistically addresses new myelin formation, not the specific glycerophospholipid/sphingolipid composition abnormality PMID 42550884 reports in existing HD myelin -- may not correct the reported lipid deficit even if remyelination occurs",
            "-10: Lowest novelty of the three -- clemastine remyelination is a well-established approach in the MS field already being extended to other diseases, offering the least new mechanistic ground in the HD myelin-lipid context specifically",
        ],
    },
    {
        "id": "C",
        "name": "Miglustat -- glucosylceramide synthase (GCS/UGCG) sphingolipid synthesis inhibition (h169, comparator, Experiment #123)",
        "drug": "Miglustat (Zavesca, FDA-approved Gaucher type 1, EMA-approved Gaucher type 1 and Niemann-Pick type C neurological symptoms) -- oral 100 mg TID, CNS-penetrant",
        "rationale": (
            "The already-tracked and already-experimented (Experiment #123) "
            "comparator addressing the sphingolipid arm of the same "
            "PMID 42550884 myelin lipidomic finding that motivates h171 -- "
            "the two hypotheses were generated from the same source paper "
            "but target different myelin lipid classes (sphingolipid "
            "synthesis versus glycerophospholipid/plasmalogen synthesis)."
        ),
        "mechanism": (
            "Miglustat inhibits glucosylceramide synthase (GCS/UGCG), "
            "reducing glucosylceramide-derived sphingolipid accumulation "
            "in oligodendrocyte ER -- the synthesis-side sphingolipid "
            "pathway reported altered alongside glycerophospholipids in "
            "the same enriched HD myelin extracts, but a chemically "
            "distinct lipid class from the plasmalogens fenofibrate and "
            "clemastine's downstream remyelination address."
        ),
        "evidence_score": 44,
        "feasibility_score": 70,
        "novelty_score": 30,
        "scoring_notes": [
            "+14: Confirmed CNS penetration and regulatory approval specifically for a CNS neurological indication (Niemann-Pick type C), a stronger brain-exposure precedent than fenofibrate's uncertain high-dose-only penetration",
            "+10: Drawn from the same source finding (PMID 42550884) as h171, giving both hypotheses an identical evidentiary anchor for the underlying myelin lipid abnormality",
            "-20: Already directly scored on its own merits in Experiment #123 (composite 54.3/100) -- reappearing here as a comparator adds no new evidence for miglustat itself, only a new point of comparison against h171 and h121",
            "-14: Addresses sphingolipid synthesis, a separate lipid class from the plasmalogen glycerophospholipids specifically implicated by name in the source paper's title finding -- the mechanistic link to the paper's headline result is more indirect than fenofibrate's",
        ],
    },
]


def score_strategy(s):
    weights = {"evidence_score": 0.40, "feasibility_score": 0.35, "novelty_score": 0.25}
    return round(
        s["evidence_score"] * weights["evidence_score"]
        + s["feasibility_score"] * weights["feasibility_score"]
        + s["novelty_score"] * weights["novelty_score"],
        1,
    )


def run():
    results = []
    for s in STRATEGIES:
        composite = score_strategy(s)
        results.append({**s, "composite_score": composite})

    results.sort(key=lambda x: x["composite_score"], reverse=True)

    report_lines = [
        "# Experiment #126 — Fenofibrate / Plasmalogen Restoration (Myelin Lipid Pathway): The Only Uncovered Hypothesis Built On An Already-Approved Drug",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h171  ",
        "**Target:** Myelin glycerophospholipid and sphingolipid composition in HD white matter — plasmalogen biosynthesis, new-myelin formation, and sphingolipid synthesis as three distinct intervention nodes  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "PMID 42550884 (Aug 2026, Journal of Huntington's Disease) is the "
        "first lipidomic study of enriched myelin extracts from three HD "
        "white matter tracts (internal capsule, dorsomedial prefrontal "
        "cortex, corpus callosum), reporting altered glycerophospholipid "
        "AND sphingolipid profiles versus control donors. Of the 21 "
        "tracked hypotheses with no dedicated experiment, h171 is the only "
        "one whose drug options include a fully FDA-approved compound "
        "(fenofibrate) rather than a clinical-stage-only or preclinical-"
        "only candidate.",
        "",
        "**Why this differs from mechanisms already tracked:** h121 "
        "(clemastine/benztropine, CHRM1 antagonism driving new OPC-derived "
        "remyelination) and h169 (miglustat, GCS/UGCG sphingolipid "
        "synthesis inhibition, Experiment #123) both address HD white "
        "matter pathology, but at different levels — new myelin formation "
        "versus existing-myelin lipid composition versus a different lipid "
        "class within that composition. This is the first experiment to "
        "compare all three myelin-lipid strategies directly against each "
        "other on evidence, feasibility, and novelty grounds.",
        "",
        "**Honest limitation:** the motivating lipidomic finding is only "
        "weeks old at the time of this experiment and purely observational "
        "— it establishes that HD myelin lipid composition differs from "
        "control, not that restoring any single lipid class would slow "
        "disease progression or that the direction of the change (versus "
        "being a downstream consequence of white matter damage) points "
        "toward supplementation rather than a compensatory response.",
        "",
        "## Strategies Evaluated",
        "",
    ]

    for s in results:
        report_lines += [
            f"### Strategy {s['id']}: {s['name']}",
            f"**Composite Score: {s['composite_score']}/100**  ",
            f"Evidence: {s['evidence_score']} | Feasibility: {s['feasibility_score']} | Novelty: {s['novelty_score']}",
            "",
            f"**Rationale:** {s['rationale']}",
            "",
            f"**Mechanism:** {s['mechanism']}",
            "",
            "**Scoring breakdown:**",
        ]
        for note in s["scoring_notes"]:
            report_lines.append(f"- {note}")
        report_lines.append("")

    best = results[0]
    report_lines += [
        "## Conclusions",
        "",
        f"**Best strategy: {best['name']} (Score: {best['composite_score']}/100)**",
        "",
        "Clemastine/benztropine (h121) scores highest here, on the strength "
        "of being the only strategy of the three with a completed, "
        "positive human randomized trial demonstrating remyelination in a "
        "different demyelinating disease (ReBUILD, MS). Fenofibrate "
        "(h171) is the only strategy built on a fully-approved compound "
        "and directly targets the specific glycerophospholipid class named "
        "in the motivating paper, but has zero neurodegeneration-specific "
        "human data and uncertain CNS penetration at standard dosing. "
        "Miglustat (h169) has the strongest CNS-penetration precedent of "
        "the three (approved specifically for a CNS indication) but "
        "addresses a chemically distinct lipid class and was already "
        "scored on its own merits in Experiment #123.",
        "",
        "Recommended next steps:",
        "1. Determine the direction of causation for the PMID 42550884 "
        "finding — whether plasmalogen/sphingolipid depletion in HD myelin "
        "precedes white matter atrophy (supporting restoration therapy) or "
        "follows it (making restoration unlikely to help) — before further "
        "scoring any of the three strategies",
        "2. Test fenofibrate at CNS-penetrant high-dose regimens in an HD "
        "mouse model with the same myelin lipidomic assay used in "
        "PMID 42550884, to establish whether PPAR-alpha activation actually "
        "shifts the specific lipid classes reported altered",
        "3. Consider whether clemastine's new-myelin-formation mechanism "
        "and fenofibrate's existing-myelin lipid-restoration mechanism are "
        "complementary rather than competing, since one produces new "
        "sheaths and the other corrects the lipid chemistry of both new "
        "and existing sheaths",
        "4. Treat all three as early-stage repurposing hypotheses pending "
        "HD-specific animal data — none has been tested in an HD model to "
        "date, unlike several other tracked hypotheses with existing R6/2 "
        "or YAC128 evidence",
        "",
        "**Honest assessment:** none of the three strategies compared here "
        "has been tested in an HD-specific model of any kind — this "
        "experiment ranks them on cross-disease human trial depth and "
        "mechanistic proximity to a three-week-old observational finding, "
        "not on demonstrated HD efficacy. That distinction matters more "
        "here than in most tracked hypotheses, where at least some HD "
        "mouse or cell data exists.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 126,
        "hypothesis": "h171",
        "date": datetime.utcnow().isoformat(),
        "target": "Myelin glycerophospholipid and sphingolipid composition in HD white matter — plasmalogen biosynthesis, new-myelin formation, and sphingolipid synthesis as three distinct intervention nodes",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_126_fenofibrate_plasmalogen_myelin_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_126_fenofibrate_plasmalogen_myelin_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #126 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_126_fenofibrate_plasmalogen_myelin_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
