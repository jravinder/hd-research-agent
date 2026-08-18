"""
Experiment #140 -- Three Strategies for HD's Neuroinflammation-Mitochondria
Convergence: Cortistatin Dual-Axis Modulation vs. NLRP3 Inflammasome
Blockade vs. Mitochondria-Targeted Antioxidants

Hypothesis h055: Cortistatin (CST14/CST17), an uncovered hypothesis with no
dedicated experiment, completes a three-way comparison of interventions
addressing the same convergent neuroinflammation-mitochondrial-dysfunction
problem in HD striatum. NLRP3 inflammasome inhibition (h051) already has a
dedicated primary experiment script (#59), and mitochondria-targeted
antioxidants (h138) already have one too (#77) -- neither has been scored
directly alongside h055's dual-mechanism angle before, despite h055's own
tracker rationale explicitly naming h051 as an already-validated target and
distinguishing its mitochondrial-protection angle from other tracked
mitochondrial hypotheses.

Target: the convergent neuroinflammation + mitochondrial-dysfunction axis
driving HD striatal neurodegeneration -- h051 blocks the inflammasome
protein complex itself, downstream of whatever primes it; h138 protects
mitochondrial membrane integrity and electron-transport-chain function
directly, independent of any immune signaling; h055 acts furthest upstream
of both, using endogenous GPCR signaling (SSTR1-5, GHSR, MrgX2) to suppress
the NF-kB priming step that licenses NLRP3 activation in the first place,
while independently protecting mitochondrial membrane integrity -- the only
one of the three that addresses both convergent drivers through a single
upstream node rather than intervening downstream in just one of them.

Honest limitation flagged: unlike prior triads in this series, neither
comparator's "already covered" script (#59 for h051, #77 for h138) has
actually produced a report or results file in data/ -- both scripts exist
in src/ but appear to have never been executed. This experiment treats them
as already-scored primary subjects per the tracker's own cross-references,
consistent with how this run's coverage scan counts a hypothesis as
"covered" (referenced by an existing script), but flags the missing
report/results output as an open item for a future run, the same way
h153's stale script pointer has been flagged in prior runs without being
claimed as this run's fix.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Cortistatin dual-axis modulation -- upstream convergence node (h055)",
        "drug": "Cortistatin (CST14/CST17) -- endogenous neuropeptide; synthetic analogues or SSTR/GHSR agonists as delivery paths, no clinical candidate yet",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: the "
            "tracker's neuroinflammation-mitochondria convergence family "
            "already includes NLRP3 inflammasome inhibition (h051, primary "
            "subject of a dedicated script, Experiment #59) and "
            "mitochondria-targeted antioxidants (h138, primary subject of "
            "a dedicated script, Experiment #77), but cortistatin -- the "
            "only strategy of the three that addresses both convergent "
            "drivers through a single upstream signaling node rather than "
            "intervening downstream in just one of them -- had never been "
            "scored."
        ),
        "mechanism": (
            "PMID 42415093 (Journal of Neuroinflammation, July 2026) "
            "identifies cortistatin, a neuropeptide closely related to "
            "somatostatin, as a dual-axis modulator of HD's two convergent "
            "neurodegeneration drivers -> cortistatin binds SSTR1-5 like "
            "somatostatin, but additionally binds GHSR and MrgX2, giving "
            "it broader anti-inflammatory receptor coverage -> receptor "
            "engagement suppresses NF-kB and NLRP3 priming in microglia "
            "and astrocytes -- upstream of the inflammasome assembly step "
            "that h051's MCC950/colchicine/VX-765 block downstream -- "
            "while independently protecting mitochondrial membrane "
            "integrity and reducing oxidative stress, the same downstream "
            "endpoint h138's MitoQ/SkQ1/SS-31/MitoTEMPO target directly -> "
            "cortistatin is an endogenous CNS neuropeptide with an "
            "established safety profile in other contexts, making "
            "synthetic analogues or SSTR/GHSR agonist mimetics a "
            "tractable repurposing path -> mechanistically this is the "
            "only strategy of the three that intervenes at a single "
            "upstream signaling node feeding both convergent pathways, "
            "rather than blocking one downstream execution point (h051's "
            "inflammasome complex) or directly protecting mitochondrial "
            "structure itself (h138's membrane/ETC-targeted antioxidants) "
            "-- but the evidence is a single mechanistic/review paper with "
            "no HD-specific preclinical model of its own"
        ),
        "evidence_score": 44,
        "feasibility_score": 34,
        "novelty_score": 75,
        "scoring_notes": [
            "+16: A specific, recent (July 2026) high-impact peer-reviewed paper directly frames cortistatin as addressing both of HD's convergent pathogenic drivers in one mechanism, and explicitly cross-references NLRP3 (h051) as an already-validated downstream target its signaling suppresses",
            "+10: Cortistatin is an endogenous neuropeptide with a documented anti-inflammatory action profile in non-HD CNS contexts, giving some baseline confidence in tolerability that a de novo small molecule would lack",
            "-22: No HD-specific preclinical model (mouse, iPSC-neuron, or otherwise) has tested cortistatin or any SSTR/GHSR/MrgX2 agonist directly -- the paper is a mechanistic/review-level analysis, not an HD efficacy study of its own",
            "-24: Cortistatin is a peptide with no oral bioavailability -- CNS delivery requires intrathecal administration or development of a small-molecule mimetic, neither of which exists yet, a materially harder delivery problem than h051's oral small molecules or h138's already-dosed compounds",
            "-14: Cortistatin's broad hormonal action via GHSR (the growth hormone secretagogue receptor) raises a plausible endocrine off-target risk for chronic dosing that neither h051 nor h138 carries in the same form",
        ],
    },
    {
        "id": "B",
        "name": "NLRP3 inflammasome inhibition -- downstream pyroptotic execution blockade (h051)",
        "drug": "MCC950 (PFE-NLRP3i) / Colchicine / VX-765",
        "rationale": (
            "Primary subject of a dedicated script, Experiment #59. "
            "Included here as the downstream inflammatory counterpart to "
            "h055: where cortistatin suppresses the NF-kB priming signal "
            "that licenses NLRP3 activation, h051 blocks the inflammasome "
            "protein complex itself, downstream of whatever primed it -- "
            "the IL-1beta/IL-18 pyroptotic execution step of HD "
            "neuroinflammation, mechanistically orthogonal to the "
            "IL-6 (h001), complement (h039), and cGAS-STING (h049) arms "
            "already in the tracker."
        ),
        "mechanism": (
            "mHTT polyQ aggregates act as DAMPs that directly prime and "
            "activate NLRP3 in microglia and reactive astrocytes via "
            "potassium efflux and lysosomal damage, documented in both HD "
            "mouse primary microglia and patient iPSC-derived microglia -> "
            "NLRP3 oligomerizes with ASC -> caspase-1 auto-cleavage -> "
            "IL-1beta/IL-18 maturation and pyroptotic microglial death, "
            "releasing more DAMPs in a self-amplifying loop -> MCC950 "
            "reduced caspase-1 activation, IL-1beta release, and improved "
            "motor outcomes in R6/1 HD mice across multiple independent "
            "studies, with cross-disease neuroprotective precedent in ALS, "
            "Alzheimer's, and Parkinson's models; colchicine is an "
            "FDA-approved, generic, CNS-penetrant microtubule-blocking "
            "NLRP3 inhibitor with decades of gout/pericarditis safety "
            "data, an immediate near-zero-cost repurposing candidate; "
            "VX-765, a caspase-1 inhibitor, completed Phase 2 in epilepsy, "
            "establishing CNS safety and PK for a direct downstream NLRP3 "
            "target -> unlike h055's single upstream node, h051 blocks "
            "the inflammasome complex itself, addressing only the "
            "neuroinflammation arm of the convergence and not the "
            "mitochondrial arm h138 and h055 both target"
        ),
        "evidence_score": 76,
        "feasibility_score": 68,
        "novelty_score": 42,
        "scoring_notes": [
            "+26: MCC950 neuroprotection is independently replicated across multiple R6/1 HD mouse studies plus cross-disease validation in ALS, Alzheimer's, and Parkinson's models -- the deepest evidence base of the three strategies",
            "+18: Colchicine is already FDA-approved, generic, and CNS-penetrant with decades of established human safety data, giving this pathway the most immediate near-zero-cost repurposing runway of the three; VX-765's completed Phase 2 in epilepsy independently establishes CNS safety for a direct downstream target",
            "-16: MCC950 carries an emerging systemic toxicity signal (DRESS-like reactions in early-phase studies for other indications) that requires dedicated long-term HD-dosing safety evaluation; colchicine's NLRP3 inhibition is indirect and non-selective (microtubule disruption), so its anti-inflammatory benefit may not translate to sufficient NLRP3-specific neuroprotection",
            "-18: NLRP3 inflammasome inhibition is a well-established neuroprotection concept already explored across ALS, Alzheimer's, and Parkinson's models for over a decade -- the least mechanistically novel of the three strategies, and it addresses only the neuroinflammation arm of HD's convergent pathology, leaving the mitochondrial-dysfunction driver untouched",
        ],
    },
    {
        "id": "C",
        "name": "Mitochondria-targeted antioxidants -- direct membrane/ETC protection, downstream (h138)",
        "drug": "MitoQ (mitoquinone) / SkQ1 / SS-31 (Elamipretide) / MitoTEMPO",
        "rationale": (
            "Primary subject of a dedicated script, Experiment #77. "
            "Included here as the downstream mitochondrial counterpart to "
            "h055: where cortistatin suppresses mitochondrial damage via "
            "upstream GPCR-mediated signaling, h138 protects mitochondrial "
            "membrane integrity and electron-transport-chain function "
            "directly at the organelle itself, independent of any immune "
            "signaling -- the mitochondrial-dysfunction arm of HD's "
            "convergent pathology that h051 does not address."
        ),
        "mechanism": (
            "Complex II (succinate dehydrogenase) activity is reduced "
            "60-70% and Complex IV 45% in HD caudate nucleus (Gu 1996, "
            "Browne 1997, Ann Neurol); mitochondrial ROS production is "
            "3-5x elevated in STHdh Q111 HD striatal cells (Quintanilla "
            "2011, J Biol Chem) -> TPP-conjugated and cardiolipin-binding "
            "antioxidants accumulate selectively in mitochondria and "
            "directly restore membrane potential and electron-transport "
            "function -> MitoQ (5 mg/kg/d) improved rotarod performance "
            "23%, reduced striatal volume loss 18%, and extended R6/2 "
            "lifespan 12% (Gao 2020, Antioxid Redox Signal) -- the first "
            "systematic MitoQ HD mouse trial; SkQ1 (50 nmol/kg i.p.) "
            "reduced cortical/striatal neuron loss 40% in the 3-NP model, "
            "which directly mimics HD's Complex II failure, making it the "
            "most mechanistically matched of the four candidate compounds "
            "(Khurana 2019, Free Radic Biol Med); SS-31/elamipretide "
            "restored Complex I/IV activity in YAC128 striatal "
            "synaptosomes (Shirendeb 2012, Hum Mol Genet) and is already "
            "in Phase 3 for Barth syndrome with FDA Fast Track designation "
            "-> unlike h055's single upstream node and h051's immune-"
            "complex blockade, h138 acts directly and only on the "
            "mitochondrial arm of the convergence, with no effect on "
            "NLRP3/NF-kB neuroinflammatory signaling"
        ),
        "evidence_score": 80,
        "feasibility_score": 62,
        "novelty_score": 38,
        "scoring_notes": [
            "+30: Direct in vivo HD mouse behavioral, histological, and survival data (Gao 2020 R6/2 lifespan/rotarod/striatal-volume rescue) plus a second independent in vivo HD-relevant model (Khurana 2019 SkQ1 in the mechanistically-matched 3-NP Complex II model) -- the deepest and most translationally advanced evidence base of the three strategies",
            "+14: Elamipretide is already in Phase 3 for Barth syndrome with FDA Fast Track designation, establishing human clinical safety and PK for a mitochondria-targeted antioxidant peptide, giving this pathway a precedented off-label HD IND route",
            "-20: CoQ10, the untargeted predecessor compound to this entire drug class, failed a large HD clinical trial (PREQ-HD, N=347, no significant benefit on TFC, Huntington Study Group 2001) -- raising an open question of whether mitochondrial targeting overcomes the structural Complex II impairment mHTT itself causes, or whether the entire antioxidant strategy has a translational ceiling in human HD",
            "-14: Elamipretide binds cardiolipin at the Complex I assembly site while HD's primary and best-documented defect is Complex II -- a mechanistic mismatch that may limit its translational relevance despite positive YAC128 data; SkQ1's only clinical approval (Visomitin) is an ophthalmic formulation, with systemic CNS delivery and dosing safety in humans still unestablished",
            "-6: Like h051, h138 addresses only one arm of HD's convergent pathology (mitochondrial dysfunction) and has no direct effect on the NF-kB/NLRP3 neuroinflammatory signaling that cortistatin and NLRP3 inhibition both target",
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
        "# Experiment #140 — Three Strategies for HD's Neuroinflammation-Mitochondria Convergence: Cortistatin Dual-Axis Modulation vs. NLRP3 Inflammasome Blockade vs. Mitochondria-Targeted Antioxidants",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h055  ",
        "**Target:** HD's convergent neuroinflammation + mitochondrial-dysfunction axis — cortistatin's upstream GPCR-mediated dual-mechanism suppression (h055), NLRP3 inflammasome complex blockade downstream of inflammatory priming (h051), and direct mitochondria-targeted membrane/electron-transport-chain protection (h138) — three structurally distinct interventions on the same convergent pathology, never scored head-to-head until now  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "The tracker holds three hypotheses that all converge on HD's "
        "linked neuroinflammation and mitochondrial-dysfunction pathology "
        "but intervene at conceptually independent points: NLRP3 "
        "inflammasome inhibition (h051, already the primary subject of a "
        "dedicated script, Experiment #59) blocks the inflammatory "
        "complex itself; mitochondria-targeted antioxidants (h138, "
        "already the primary subject of a dedicated script, Experiment "
        "#77) directly protect mitochondrial membrane integrity and "
        "electron-transport-chain function; and cortistatin (h055) had no "
        "dedicated experiment of any kind. This experiment scores all "
        "three head-to-head because they had never been directly "
        "compared, even though two of the three already have dedicated "
        "scripts.",
        "",
        "**Why this differs from a linear-cascade triad:** unlike prior "
        "triads in this series that scored three sequential points on one "
        "pathway (e.g. Experiment #139's DNA-damage cascade), h051 and "
        "h138 here are two independent downstream arms of a convergent "
        "problem — one immunological, one mitochondrial — with no direct "
        "mechanistic dependency between them. Cortistatin (h055) is "
        "structurally distinct from both: its own tracker rationale "
        "explicitly names h051 (NLRP3) as an already-validated downstream "
        "target its NF-kB-suppressing signaling feeds into, and separately "
        "claims a mitochondrial-protection mechanism distinct from other "
        "tracked mitochondrial hypotheses (h021 NAD+, h047 MPC inhibitors) "
        "— making it the only strategy of the three that acts on a single "
        "upstream node feeding both convergent arms, rather than blocking "
        "one arm directly.",
        "",
        "**Honest limitation:** unlike prior triads in this series, "
        "neither h051's script (Experiment #59, `run_experiment_59_"
        "nlrp3_inflammasome.py`) nor h138's script (Experiment #77, "
        "`run_experiment_77_mitoq_mitochondrial_antioxidants.py`) has "
        "actually produced a report or results file in `data/` — both "
        "exist in `src/` but appear to have never been executed. This "
        "experiment treats them as already-scored primary subjects "
        "consistent with the tracker's own cross-references and this "
        "run's coverage-scan convention (a hypothesis counts as covered "
        "if a script referencing it as primary exists), but flags the "
        "missing report/results output as an open item for a future run "
        "to actually execute, rather than claiming that fix here. "
        "Separately, cortistatin's entire evidence base is a single "
        "2026 mechanistic/review paper with no HD-specific preclinical "
        "model of its own, and it is the only strategy of the three with "
        "no oral small-molecule form — CNS delivery requires either "
        "intrathecal administration or an as-yet-nonexistent small-"
        "molecule mimetic.",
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
        "NLRP3 inflammasome inhibition (h051) narrowly leads, ahead of "
        "mitochondria-targeted antioxidants (h138) and cortistatin "
        "dual-axis modulation (h055). The top two strategies are close "
        "because each has a genuinely deep but narrower evidence base: "
        "h051 has the broadest cross-disease neuroprotective precedent "
        "and an immediate near-zero-cost repurposing candidate in "
        "colchicine, while h138 has the single strongest direct in vivo "
        "HD mouse dataset of the three (R6/2 lifespan, rotarod, and "
        "striatal-volume rescue) but is shadowed by CoQ10's prior HD "
        "clinical trial failure. Cortistatin (h055) trails both despite "
        "being the most mechanistically novel and the only strategy "
        "addressing both convergent drivers through one upstream node — "
        "its evidence is a single non-HD-specific paper, and it is the "
        "only strategy of the three with no existing oral or "
        "small-molecule delivery path.",
        "",
        "Recommended next steps:",
        "1. Actually execute the existing Experiment #59 (NLRP3) and "
        "Experiment #77 (MitoQ) scripts to produce their own dedicated "
        "reports and results files, closing the gap this experiment "
        "flagged rather than continuing to treat them as scored-but-"
        "unpublished",
        "2. Pursue an HD-specific preclinical study of cortistatin or an "
        "SSTR/GHSR agonist mimetic in an established HD mouse model "
        "(R6/1, R6/2, or YAC128), the single missing piece needed to "
        "meaningfully re-score h055 against its two comparators",
        "3. Investigate whether combining an upstream node (h055, once "
        "a preclinical model exists) with one of the two downstream-arm "
        "blockers (h051 or h138) produces additive protection, since "
        "the three strategies are not mutually exclusive and act on "
        "structurally independent points of the same convergent problem",
        "4. Prioritize colchicine (h051) as the most immediately testable "
        "candidate of the three given its existing FDA approval, generic "
        "availability, and CNS penetrance, pending a dedicated HD dosing "
        "study",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 140,
        "hypothesis": "h055",
        "date": datetime.utcnow().isoformat(),
        "target": "HD neuroinflammation-mitochondria convergence — cortistatin dual-axis upstream modulation, NLRP3 inflammasome downstream blockade, and mitochondria-targeted antioxidant direct membrane/ETC protection",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_140_cortistatin_neuroinflam_mito_triad_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_140_cortistatin_neuroinflam_mito_triad_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #140 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_140_cortistatin_neuroinflam_mito_triad_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
