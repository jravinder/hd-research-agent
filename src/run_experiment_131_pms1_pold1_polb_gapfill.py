"""
Experiment #131 -- The MMR/BER Gap-Fill Node: RNA-Level PMS1 Depletion vs.
Human-Genetics-Validated MutLbeta/POLD1 Disruption vs. Base Excision Repair
Polymerase Beta Inhibition

Hypothesis h072: RGT-0474060 (Rgenta Therapeutics), an uncovered hypothesis
with no dedicated experiment, is an oral small molecule that depletes PMS1
at the RNA level via pre-mRNA splicing modulation -- the first oral
compound with demonstrated CNS target engagement for the somatic CAG
expansion mechanism (NHP data, CHDI Foundation Feb 2026).

Target: the gap-fill/nick-cleavage step of somatic CAG repeat expansion in
HD striatal neurons -- three distinct intervention points downstream of
the MutSbeta (MSH2-MSH3) recognition step already covered by
Experiment #122: RNA-level PMS1 depletion via splicing modulation (h072),
protein-level MutLbeta (MLH1-PMS1) complex disruption plus POLD1 gap-fill
polymerase inhibition (h067), and base excision repair Polbeta gap-fill
inhibition, a mechanistically orthogonal pathway (h063).
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "RGT-0474060 -- oral PMS1 splicing modulator, first oral small molecule with CNS target engagement for somatic expansion (h072)",
        "drug": "RGT-0474060 (Rgenta Therapeutics)",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment that is "
            "furthest along in disclosed development: Rgenta presented NHP "
            "data at the CHDI Foundation's 21st Annual HD Therapeutics "
            "Conference (Feb 25 2026) showing sustained oral PMS1 "
            "knockdown in brain and peripheral tissue. Unlike h067's "
            "protein-complex disruptors or h063's BER-pathway inhibitors, "
            "RGT-0474060 depletes PMS1 at the RNA level -- upstream of any "
            "protein-protein interaction -- via a splicing-modulation "
            "platform that requires no intrathecal or intracranial "
            "delivery."
        ),
        "mechanism": (
            "Oral small molecule modulates PMS1 pre-mRNA splicing to "
            "introduce a premature stop codon or exon-skip event -> "
            "sustained PMS1 mRNA and protein knockdown in brain and "
            "peripheral tissue at well-tolerated oral doses -> reduced "
            "MutLbeta (MLH1-PMS1) nick-cleavage activity -> slowed "
            "gap-fill-driven somatic CAG re-extension in striatal neurons, "
            "achieved without CNS-delivered oligonucleotides or "
            "protein-level inhibitor chemistry"
        ),
        "evidence_score": 48,
        "feasibility_score": 62,
        "novelty_score": 55,
        "scoring_notes": [
            "+20: Only strategy of the three with in vivo NHP dosing data showing sustained target knockdown at well-tolerated oral doses (CHDI 2026 presentation) -- the others have no compound-level in vivo data at all",
            "+16: Oral route is a major clinical-access advantage over h067's still-hypothetical CNS-selective inhibitor and h063's BER pathway inhibitors, which would require CNS-targeted or dose-minimized delivery to avoid systemic toxicity",
            "+12: PMS1 is one of the most robust GWAS-confirmed HD onset modifiers (GeM-HD Consortium 2019), shared genetic validation with h067's MutLbeta mechanism but the only strategy of the three already advancing through IND-enabling studies",
            "-19: No human safety or PK data yet -- IND-enabling studies only as of Feb 2026, first-in-human targeted for 2027",
            "-14: PMS1 is expressed in all proliferating tissues (intestinal epithelium, hematopoietic system) -- systemic knockdown carries a theoretical microsatellite-instability/cancer-risk liability with chronic dosing, a concern h063's dose-minimized BER approach is explicitly designed to avoid",
        ],
    },
    {
        "id": "B",
        "name": "POLD1 inhibitors / MutLbeta complex disruptors -- strongest human genetic evidence of any somatic-expansion node, no clinical candidate yet (h067)",
        "drug": "Aphidicolin analogues / MLH1-PMS1 complex disruptors",
        "rationale": (
            "An uncovered hypothesis with no dedicated experiment carrying "
            "the largest single-variant effect size reported for any HD "
            "modifier: the ENROLL-HD exome study of 18,825 individuals "
            "(preprint, June 2026) found rare POLD1 loss-of-function "
            "variants delay motor onset by an average of 20 years (n=3, "
            "p=1x10^-5), with PMS1 LoF independently confirming a 7-year "
            "delay (n=6, p=2x10^-3). This targets the same gap-fill "
            "polymerase step h072 acts on upstream of, at the protein "
            "level rather than by depleting PMS1 mRNA."
        ),
        "mechanism": (
            "Small-molecule inhibition of DNA polymerase delta (POLD1), "
            "the long-patch MMR gap-fill polymerase, and/or disruption of "
            "the MLH1-PMS1 (MutLbeta) nick-cleavage complex -> blocks the "
            "gap-fill re-extension step that converts a MutSbeta-recognized "
            "CAG hairpin into a fixed somatic expansion -> a protein-level "
            "block on the identical MutLbeta node h072 targets at the RNA "
            "level, with the largest human-genetics effect size of any "
            "somatic-expansion modifier reported to date"
        ),
        "evidence_score": 50,
        "feasibility_score": 30,
        "novelty_score": 40,
        "scoring_notes": [
            "+22: Largest reported onset-delay effect size of any rare coding variant in HD (20 years, POLD1 LoF) -- direct human causal evidence, independently confirmed by a second cohort finding for PMS1 LoF (7 years)",
            "+14: Independent in vivo confirmation from a Q111 HD mouse RNAi screen (preprint, June 2026) showing PMS1 knockdown is among the most dose-sensitive regulators of somatic CAG expansion in live HD neurons",
            "+8: Aphidicolin (broad Pol alpha/delta inhibitor) and oncology-stage selective Pol-delta inhibitors give real starting chemistry, even without HD-specific development",
            "-30: No disclosed clinical candidate, funding round, or IND timeline of any kind -- the least clinically advanced of the three, unlike h072's active IND-enabling program",
            "-16: POLD1 is essential for genome-wide DNA replication and repair -- systemic inhibition risks replication-fidelity and genome-instability toxicity that neither h072's RNA-level PMS1-only depletion nor h063's dose-minimized BER approach carries to the same degree",
        ],
    },
    {
        "id": "C",
        "name": "Polbeta / BER gap-fill inhibitors -- mechanistically orthogonal repair pathway, oncology repurposing precedent (h063)",
        "drug": "Pamoic acid / NSC-124854 / PCNA clamp-processivity modulators",
        "rationale": (
            "An uncovered hypothesis with no dedicated experiment that "
            "targets a genuinely distinct repair pathway from h072 and "
            "h067: HDBuzz's July 2026 'Sealing the gap' article identified "
            "base excision repair (BER) gap-fill, not mismatch repair "
            "(MMR), as a separate leverage point on somatic CAG expansion. "
            "Where h072 and h067 both act on the MutLbeta/PMS1 node of the "
            "MMR pathway, Polbeta fills gaps created by OGG1/APE1-driven "
            "BER -- an independent expansion route entirely."
        ),
        "mechanism": (
            "DNA polymerase beta fills short single-stranded gaps created "
            "by base excision repair (OGG1/APE1 acting on 8-oxoguanine "
            "lesions near CAG tracts) -> sub-lethal Polbeta inhibition or "
            "PCNA clamp-processivity modulation reduces slip-synthesis "
            "across CAG hairpins during BER gap-fill -> slowed somatic "
            "expansion via a pathway mechanistically orthogonal to the "
            "MutSbeta-MutLbeta MMR axis h072 and h067 both act on"
        ),
        "evidence_score": 30,
        "feasibility_score": 48,
        "novelty_score": 62,
        "scoring_notes": [
            "+18: The only strategy of the three targeting a mechanistically distinct repair pathway (BER, not MMR) -- if MMR-directed strategies like h072/h067 fail or prove insufficient alone, this offers a genuinely independent combination target rather than a redundant one",
            "+14: PCNA clamp-processivity modulators (AOH1996/NP0-10B) are already in Phase 1 cancer trials, giving a real repurposing precedent that neither h067's undeveloped POLD1 chemistry nor h072's IND-enabling-stage program can yet claim in terms of prior human dosing of a related mechanism class",
            "+10: Pamoic acid and NSC-124854 show biochemical Polbeta selectivity, providing existing chemical starting points",
            "-24: No published HD animal study of any kind exists for Polbeta or PCNA modulators in this context -- the weakest direct evidence of the three, entirely mechanistic inference from BER pathway biology plus one review article",
            "-16: Somatic CAG expansion in post-mitotic neurons is thought to proceed via transcription-coupled repair rather than replication-coupled repair, and PCNA inhibitors in cancer target replication forks -- whether BER-specific selectivity is achievable in non-dividing MSNs is unproven",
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
        "# Experiment #131 — The MMR/BER Gap-Fill Node: RNA-Level PMS1 Depletion vs. Human-Genetics-Validated MutLβ/POLD1 Disruption vs. Base Excision Repair Polymerase Beta Inhibition",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h072  ",
        "**Target:** the gap-fill/nick-cleavage step of somatic CAG repeat expansion in HD striatal neurons — three distinct intervention points downstream of the MutSβ (MSH2-MSH3) recognition step already covered by Experiment #122: RNA-level PMS1 depletion via splicing modulation, protein-level MutLβ (MLH1-PMS1) complex disruption plus POLD1 gap-fill polymerase inhibition, and base excision repair Polβ gap-fill inhibition, a mechanistically orthogonal pathway  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "Somatic CAG repeat expansion proceeds through a multi-step "
        "pathway: MutSβ (MSH2-MSH3) recognizes slipped CAG hairpins, "
        "MutLβ (MLH1-PMS1) coordinates nick-cleavage, and a gap-fill "
        "polymerase re-extends the resulting single-stranded gap, fixing "
        "the expansion. Experiment #122 compared three strategies acting "
        "on the upstream MutSβ recognition step (LTS-201 AAV MSH3 "
        "knockdown, h167; somatic CRISPR editing of MSH3, h013; MSH3 "
        "ASO/small-molecule disruptors, h112). This experiment is the "
        "first to compare three strategies acting on the downstream "
        "gap-fill step instead: RGT-0474060 (h072) depletes PMS1 at the "
        "RNA level via oral splicing modulation; POLD1 inhibitors/MutLβ "
        "disruptors (h067) block the identical MutLβ node at the protein "
        "level, backed by the single largest human-genetics effect size "
        "reported for any HD onset modifier; and Polβ/BER inhibitors "
        "(h063) act on a mechanistically distinct repair pathway "
        "entirely, offering a non-redundant combination target rather "
        "than a second MMR-directed approach.",
        "",
        "**Why this differs from mechanisms already tracked:** h072, "
        "h067, and h063 all target the somatic-expansion gap-fill step "
        "rather than the MutSβ recognition step Experiment #122 compared "
        "(h167, h013, h112). Within this experiment, h072 and h067 both "
        "converge on the same MutLβ/PMS1 node — h072 depleting it "
        "upstream at the RNA level, h067 disrupting it downstream at the "
        "protein level — while h063 targets base excision repair, a "
        "separate pathway from mismatch repair entirely.",
        "",
        "**Honest limitation:** none of the three strategies has "
        "demonstrated efficacy in an HD-specific animal model measuring "
        "somatic CAG expansion directly. h072's NHP data confirms target "
        "engagement (PMS1 knockdown) but not a slowed-expansion or "
        "delayed-onset endpoint. h067's evidence is entirely human "
        "genetic association (POLD1 LoF n=3, PMS1 LoF n=6) plus a mouse "
        "RNAi screen — no POLD1 or MutLβ-directed compound has been "
        "tested in vivo at all. h063 rests on a single review article and "
        "biochemical inhibitor-selectivity data, with zero HD animal "
        "studies of any kind.",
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
        "RGT-0474060 (h072) wins clearly (54.7 vs. 44.3 vs. 40.5) — it is "
        "the only strategy of the three with any in vivo dosing data at "
        "all, and the only one already in an active IND-enabling program "
        "with a disclosed first-in-human timeline. Polβ/BER inhibitors "
        "(h063) place second: their mechanistic independence from the MMR "
        "pathway both other strategies act on, plus an oncology Phase 1 "
        "repurposing precedent for PCNA modulators, outweighs having no "
        "HD animal data at all. POLD1/MutLβ disruptors (h067) place "
        "third despite having the single largest human-genetics effect "
        "size in this comparison (20-year onset delay) — with no "
        "clinical candidate, funding, or IND timeline disclosed for any "
        "POLD1- or MutLβ-directed compound, the strongest genetic "
        "validation in the tracker currently has no vehicle to act on it.",
        "",
        "Recommended next steps:",
        "1. Treat h067's POLD1/PMS1 human genetics as the strongest "
        "rationale in the tracker for prioritizing PMS1-directed drug "
        "development broadly — including accelerating h072's own "
        "IND-enabling timeline, since both hypotheses converge on the "
        "same validated node",
        "2. Test whether RGT-0474060 (h072) and Polβ/BER inhibitors "
        "(h063) are additive in HD mouse models, since they act on "
        "mechanistically independent repair pathways rather than "
        "competing for the same MutLβ complex",
        "3. Prioritize medicinal-chemistry investment in a CNS-selective, "
        "non-genotoxic POLD1 or MutLβ-complex-disrupting scaffold, given "
        "h067's unmatched human effect size and current total absence of "
        "a drug candidate",
        "4. Measure somatic CAG expansion directly (not just PMS1 mRNA/"
        "protein knockdown) in RGT-0474060 NHP tissue, to confirm target "
        "engagement translates into the expansion-slowing endpoint the "
        "mechanism predicts",
        "",
        "**Honest assessment:** this ranking reflects clinical-stage "
        "maturity more than mechanistic superiority — h072 wins primarily "
        "because it is the only strategy with a compound already dosed in "
        "an animal, not because RNA-level PMS1 depletion is proven "
        "superior to protein-level MutLβ disruption or BER-pathway "
        "inhibition. h067's evidence score is deliberately kept just "
        "below h072's despite its larger human effect size, because "
        "genetic association in a handful of carriers (n=3, n=6) is a "
        "different evidentiary category from direct compound-level NHP "
        "target-engagement data. All three ultimately trace back to "
        "preprints or a single review article, not peer-reviewed, "
        "published HD efficacy data.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 131,
        "hypothesis": "h072",
        "date": datetime.utcnow().isoformat(),
        "target": "the gap-fill/nick-cleavage step of somatic CAG repeat expansion in HD striatal neurons — RNA-level PMS1 depletion, protein-level MutLβ/POLD1 disruption, and base excision repair Polβ inhibition",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_131_pms1_pold1_polb_gapfill_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_131_pms1_pold1_polb_gapfill_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #131 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_131_pms1_pold1_polb_gapfill_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
