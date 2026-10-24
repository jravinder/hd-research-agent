"""
Experiment #122 -- LTS-201 (AAV.DB3.miMSH3): AAV-Delivered MSH3 Knockdown
Gene Therapy for HD Somatic CAG Expansion

Hypothesis h167: LTS-201 (Latus Bio, AAV.DB3.miMSH3) -- a single deep-brain
AAV injection encoding an engineered microRNA against MSH3, delivered via a
novel proprietary AAV-DB3 capsid -- carries the highest clinical-maturity
status ("preclinical_IND_track", IND filing targeted Q3 2026) among tracked
hypotheses with no dedicated experiment.

Target: MSH3 (MutS Homolog 3) -- MutSbeta complex driver of somatic CAG
repeat expansion in HD striatal neurons.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "LTS-201 AAV.DB3.miMSH3 gene therapy (h167)",
        "drug": "LTS-201 (Latus Bio) -- AAV-DB3 capsid delivering an engineered amiRNA against MSH3 via single deep-brain injection; IND filing targeted Q3 2026",
        "rationale": (
            "The most clinically advanced uncovered hypothesis in the "
            "tracker ('preclinical_IND_track'): $97M Series A (May "
            "2026), ASGCT 2026 preclinical data presentation, and a Q3 "
            "2026 IND filing target make it the fastest-moving MSH3 "
            "program toward the clinic."
        ),
        "mechanism": (
            "AAV-DB3 capsid (medium spiny neuron + cortical projection "
            "neuron tropism) delivered by single deep-brain injection "
            "-> engineered amiRNA knocks down MSH3 mRNA -> reduced "
            "MutSbeta complex activity -> slowed somatic CAG repeat "
            "expansion in striatum over decades -> reduced mHTT "
            "toxicity accumulation, without touching HTT mRNA/protein "
            "directly"
        ),
        "evidence_score": 58,
        "feasibility_score": 45,
        "novelty_score": 62,
        "scoring_notes": [
            "+20: 39% MSH3 mRNA reduction in NHP striatum and 46% somatic instability reduction in Q140 mice (ASGCT 2026, Latus Bio) -- cross-species preclinical data already exists",
            "+15: MSH3 is a GWAS-confirmed HD onset modifier (GeM-HD 2019, rs557874816, ~6yr onset delay per allele) -- strong human genetic validation shared with h112/h013",
            "+15: Single-administration durability -- one deep-brain injection vs. repeat intrathecal dosing required by ASO comparators",
            "+10: MSH3 nullizygosity does not cause the mismatch-repair-deficiency cancers seen with other MMR gene loss (Genschel 1998, Drummond 1995) -- favorable safety rationale for knockdown",
            "-25: Deep brain injection is the most invasive delivery route among all three MSH3 modalities in the tracker -- stereotactic neurosurgery limits patient accessibility versus ASO or CRISPR delivery routes",
            "-15: No prior human use of the proprietary AAV-DB3 capsid -- no clinical safety data exists for the vector itself, only for the transgene concept",
            "-10: 27-39% MSH3 mRNA reduction may fall short of the ~100% knockdown a 2024 Nature siRNA study suggested is needed to fully stop CAG expansion",
        ],
    },
    {
        "id": "B",
        "name": "Somatic CRISPR editing of MSH3 (h013, comparator)",
        "drug": "Somatic CRISPR-Cas9 editing of MSH3 -- direct genomic disruption rather than transcript knockdown",
        "rationale": (
            "The already-tracked comparator addressing the identical "
            "MSH3 target through permanent DNA editing rather than "
            "AAV-delivered RNA interference -- the tracker's single "
            "highest-scored MSH3 entry (82), reflecting the "
            "theoretical durability of a one-time genomic edit."
        ),
        "mechanism": (
            "CRISPR-Cas9 (or base/prime editor) targeting the MSH3 "
            "locus in post-mitotic striatal neurons -> permanent "
            "disruption of MutSbeta-competent MSH3 protein production "
            "-> complete, irreversible block of somatic CAG expansion "
            "in edited cells, independent of any ongoing viral "
            "transgene expression"
        ),
        "evidence_score": 60,
        "feasibility_score": 30,
        "novelty_score": 72,
        "scoring_notes": [
            "+25: A permanent DNA edit removes the durability question entirely -- no dependence on sustained amiRNA/transgene expression over decades the way LTS-201 requires",
            "+15: Complete MSH3 knockout in R6/1 and HdhQ111 mice fully abolishes somatic CAG expansion (Wheeler 2003, Pinto 2013) -- the strongest preclinical efficacy ceiling of any MSH3-directed modality",
            "-30: No disclosed IND timeline, funding round, or capsid/delivery vehicle -- earlier-stage than LTS-201 on every disclosed clinical-readiness metric",
            "-25: Off-target CRISPR editing risk in non-dividing neurons is unrepairable by cell division-dependent DNA damage clearance, a distinct and less-characterized risk profile than RNAi knockdown",
            "-15: Permanent, irreversible genomic edits cannot be titrated or reversed if partial (not full) MSH3 loss proves insufficient or if unforeseen effects emerge, unlike dose-adjustable knockdown approaches",
        ],
    },
    {
        "id": "C",
        "name": "MSH3 ASO / small-molecule MutSbeta disruptors (h112, comparator)",
        "drug": "MSH3 ASO (Triplex Therapeutics intrathecal) / small-molecule MutSbeta PPI disruptors (Bayer preclinical) / AAV9-shMSH3",
        "rationale": (
            "The already-tracked comparator pursuing the same somatic "
            "CAG expansion mechanism through conventional oligonucleotide "
            "or small-molecule modalities -- no deep-brain surgery "
            "required, but also the earliest-stage of the three MSH3 "
            "programs on disclosed clinical timeline."
        ),
        "mechanism": (
            "Intrathecal MSH3-targeting ASO (RNase H-mediated cleavage) "
            "or small-molecule disruption of the MSH2-MSH3 "
            "protein-protein interface -> reduced MutSbeta complex "
            "activity -> slowed somatic CAG expansion, using delivery "
            "routes already validated in the clinic by tominersen and "
            "nusinersen"
        ),
        "evidence_score": 45,
        "feasibility_score": 58,
        "novelty_score": 35,
        "scoring_notes": [
            "+20: Intrathecal ASO delivery is an established clinical route with two precedent approvals (nusinersen, and tominersen's Phase 3 program) -- no novel capsid or surgical procedure required",
            "+10: A small-molecule PPI disruptor, if achievable, would be orally deliverable -- the most accessible of any MSH3-directed modality if the difficult protein-interface chemistry succeeds",
            "-20: No completed HD-specific clinical trial for any MSH3 modulator in this class -- Triplex's ASO program is still 2024-era preclinical, earlier-stage than LTS-201's Q3 2026 IND target",
            "-15: Small-molecule disruption of the MSH2-MSH3 protein-protein interface is a notoriously difficult drug discovery target with no clinical-stage compound yet",
            "-10: Repeat intrathecal dosing (unlike LTS-201's single administration or CRISPR's one-time edit) requires ongoing lumbar punctures for durable effect",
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
        "# Experiment #122 — LTS-201 (AAV.DB3.miMSH3): AAV-Delivered MSH3 Knockdown Gene Therapy",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h167  ",
        "**Target:** MSH3 (MutS Homolog 3) — MutSβ complex driver of somatic CAG repeat expansion in HD striatal neurons  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "LTS-201 (Latus Bio) is the tracked hypothesis with the most "
        "clinically advanced status ('preclinical_IND_track') that had "
        "no dedicated experiment before this run: a $97M Series A "
        "(May 2026), ASGCT 2026 preclinical data presentation, and a "
        "Q3 2026 IND filing target make it the fastest-moving MSH3 "
        "program toward the clinic among the three MSH3-directed "
        "modalities now tracked.",
        "",
        "**Why this differs from mechanisms already tracked:** h013 "
        "(somatic CRISPR editing of MSH3) targets the identical gene "
        "but through permanent DNA editing rather than AAV-delivered "
        "RNA interference — a one-time genomic edit versus an ongoing "
        "transgene-expressed knockdown. h112 (MSH3 ASO / small-molecule "
        "MutSβ disruptors) pursues the same somatic-expansion mechanism "
        "through conventional intrathecal oligonucleotide or oral "
        "small-molecule routes, avoiding LTS-201's deep-brain surgical "
        "delivery but at an earlier disclosed clinical stage. All "
        "three converge on MSH3 as the target — the strongest human "
        "genetically validated HD onset modifier (GeM-HD Consortium "
        "2019) — but differ entirely in modality and delivery "
        "invasiveness.",
        "",
        "**Honest limitation:** no MSH3-directed modality in this "
        "tracker (LTS-201, CRISPR, or ASO/small-molecule) has completed "
        "an HD-specific clinical trial. LTS-201's preclinical MSH3 "
        "knockdown (27-39% mRNA reduction) may fall short of the "
        "near-complete knockdown a 2024 Nature siRNA study suggested is "
        "needed to fully stop CAG expansion, and its AAV-DB3 capsid has "
        "no prior human safety data. Somatic CAG expansion is also a "
        "decades-long process — even a fully effective MSH3-directed "
        "therapy would need long-term follow-up to demonstrate clinical "
        "benefit.",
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
        "LTS-201 (h167) scores highest by combining cross-species "
        "preclinical validation (NHP and mouse data disclosed at ASGCT "
        "2026) with the nearest disclosed IND timeline of the three "
        "MSH3 modalities, though it loses significant points for "
        "requiring the most invasive delivery route (deep-brain "
        "injection) and for using a capsid with no prior human safety "
        "record. Somatic CRISPR editing of MSH3 (h013) offers the "
        "highest theoretical efficacy ceiling — a permanent edit fully "
        "abolishes somatic expansion in mouse models — but trails badly "
        "on feasibility with no disclosed clinical timeline and "
        "unresolved off-target risk in non-dividing neurons. MSH3 ASO / "
        "small-molecule disruptors (h112) are the least invasive option "
        "using clinically precedented delivery routes, but are the "
        "earliest-stage program with no clinical-grade compound yet.",
        "",
        "Recommended next steps:",
        "1. Track LTS-201's Q3 2026 IND filing and any disclosed "
        "Phase 1 design (dose escalation, target knockdown, follow-up "
        "duration) as the most clinically imminent MSH3 program",
        "2. Compare LTS-201's 27-39% MSH3 mRNA reduction against the "
        "knockdown threshold identified in the 2024 Nature siRNA study "
        "once human biomarker data becomes available",
        "3. Watch for off-target editing data from CRISPR/MSH3 (h013) "
        "preclinical work, which would materially change its feasibility "
        "score relative to the two knockdown-based approaches",
        "4. Monitor Triplex Therapeutics' MSH3 ASO program (h112) for "
        "progression beyond 2024-era preclinical status",
        "",
        "**Honest assessment:** this hypothesis ranks highest here on "
        "disclosed clinical-readiness timeline, not on demonstrated "
        "human efficacy — no MSH3-directed therapy of any modality has "
        "reported HD-specific clinical trial data, and LTS-201's novel "
        "AAV-DB3 capsid has never been dosed in humans.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 122,
        "hypothesis": "h167",
        "date": datetime.utcnow().isoformat(),
        "target": "MSH3 (MutS Homolog 3) — MutSbeta complex driver of somatic CAG repeat expansion in HD striatal neurons",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_122_lts201_aav_mimsh3_gene_therapy_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_122_lts201_aav_mimsh3_gene_therapy_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #122 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_122_lts201_aav_mimsh3_gene_therapy_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
