"""
Experiment #160: Oral Pseudoexon-NMD Splice Modification Gets Its Own Standalone Report

Hypothesis h087: PTC518 (PTC Therapeutics) is a first-in-class oral small
molecule that stabilizes a cryptic pseudoexon within HTT pre-mRNA. The
pseudoexon carries a premature termination codon that triggers
nonsense-mediated decay (NMD) of the aberrant transcript, lowering both
mutant and wildtype HTT without DNA editing or an oligonucleotide. The
PIVOT-HD Phase 1b trial (NCT04626245) reported ~40% CSF mHTT reduction and
significant CSF NfL lowering over 12 weeks of once-daily oral dosing.

Research question: h087 already has its own experiment script
(run_experiment_26_oral_splice_modifier_htt_lowering.py) and a tracker score
of 73 (added 2026-07-16) -- but that script imports `requests`-based PubMed
fetching plus an LLM analysis step that this cloud sandbox cannot complete
(no PubMed egress, no Ollama/Jetson reachability), so running it directly
only ever produces "staged for Jetson" placeholder findings with zero papers
found, never a real analysis. Does h087 hold up to its own dedicated,
itemized literature review and composite score, on its own terms and in its
own file, using the deterministic no-network pattern already established for
this loop's broken-script backlog (Experiments #144-#159)?

Why this hypothesis, why now: Run #247's honest note named `#26` as the next
candidate after the `#76`-`#88` sweep (closed in Run #246) and the
`#12`/`#13`/`#14`/`#18`/`#22` gap review (Run #247, Experiment #159). This
run confirmed `#26`'s own script produces no ImportError -- it runs to
completion -- but every PubMed call fails with a 403 proxy error (same
network constraint as every experiment since #104) and every LLM call
reports "LLM not available (expected in cloud)", so its "Key Findings"
section is a permanent placeholder ("staged for Jetson Ollama run --
findings pending") rather than a real analysis; the resulting report and
results file were discarded rather than carded, consistent with this
backlog's standard of not carding an experiment that produced no real
findings. Separately, this run confirmed h087 in `data/hypotheses_tracker.json`
still refers to PTC518 (matching `#26`'s own docstring) on `main` --
open PR #263 proposes reusing the `h087` slot for a different drug/mechanism
(divalent siRNA MSH3+HTT co-silencing) and has not merged; that PR is a
tracker-ID collision for a human maintainer to resolve when it merges, not
something this run touches, since `main`'s current `h087` is unambiguously
PTC518.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint reconfirmed in every run
since #104). Every citation below is carried forward verbatim from h087's
own tracker rationale (added 2026-07-16) and the existing `#26` script's
PUBMED_QUERIES/prompt block; none was independently re-verified against a
primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_160"
HYPOTHESIS_ID = "h087"
DRUG_CLASS = (
    "PTC518 (PTC Therapeutics oral once-daily pseudoexon-activating splice "
    "modifier / NMD-mediated HTT mRNA destabilizer, Phase 2 PIVOT-HD) / "
    "Branaplam (LMI070, Novartis, VIBRANT-HD paused on a peripheral "
    "neuropathy signal, comparator only) / Votoplam (NBI-827104, "
    "Neurocrine, oral HTT-lowering splice modifier, comparator only)"
)
TARGET = (
    "HTT pre-mRNA splicing -- stabilization of a cryptic intronic pseudoexon "
    "carrying a premature termination codon, triggering nonsense-mediated "
    "decay (NMD) of the aberrant HTT transcript and lowering both mutant "
    "and wildtype HTT protein (non-allele-selective). Mechanistically "
    "orthogonal to every other tracked HTT-lowering entry: not an ASO "
    "(h014 HTT1a, h026 VO659, h084 WVE-003), not an RNAi agent (h056 "
    "ALN-HTT02), not a CRISPRi silencer (h086), and not the same splicing "
    "event as h023 (SKY-0515, Skyhawk Therapeutics, a different HTT "
    "exon-skipping target)."
)

PAPERS = [
    {
        "pmid": "NCT04626245",
        "title": "PIVOT-HD Phase 1b: oral once-daily PTC518 reduced CSF mHTT by ~40% and CSF NfL significantly vs placebo over 12 weeks in HD gene-expansion carriers",
        "authors": "PTC Therapeutics, named in h087 tracker evidence_for",
        "year": 2026,
        "journal": "ClinicalTrials.gov registration + tracker rationale, not independently re-verified this run",
        "key_finding": "The strongest single data point behind h087: a completed human Phase 1b trial with a CSF pharmacodynamic biomarker (mHTT) and a neurodegeneration biomarker (NfL) both moving in the intended direction, with PK/PD alignment across dose cohorts -- the same clinical-stage biomarker tier that gave h148 (RIPK1, Experiment #157) and h149 (GBA1/GCase, Experiment #158) their scores, but here the biomarker data is HD-specific and dose-proportional rather than cross-disease extrapolation.",
        "evidence_tier": "clinical",
        "relevance": 9,
        "note": "Carried forward from h087's own tracker rationale, not independently re-confirmed against a primary source this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Pseudoexon-NMD mechanism: dose-proportional HTT mRNA lowering in peripheral blood mononuclear cells correlating with CSF biomarker reductions",
        "authors": "named in h087 tracker evidence_for",
        "year": 2026,
        "journal": "named in tracker rationale, not independently re-verified this run",
        "key_finding": "A peripheral PK/PD readout (PBMC HTT mRNA) tracking the CSF biomarker result strengthens confidence that the mechanism is doing what it claims, but a peripheral blood surrogate is not direct evidence of striatal target engagement, the tissue compartment that matters most for HD.",
        "evidence_tier": "clinical",
        "relevance": 7,
        "note": "Mechanistic corroboration, not an independent efficacy signal.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Branaplam (LMI070) VIBRANT-HD trial paused on a peripheral neuropathy safety signal, attributed to off-target SMN2/KRAS splice modulation",
        "authors": "Novartis, named in h087 tracker rationale as a comparator",
        "year": 2025,
        "journal": "named in tracker rationale, not independently re-verified this run",
        "key_finding": "The field's most direct cautionary precedent for oral small-molecule HTT-lowering splice modifiers: branaplam's toxicity is attributed to a different, broader splice-factor mechanism (SMN2/KRAS) than PTC518's HTT-specific pseudoexon, but no transcriptome-wide off-target splicing dataset for PTC518 itself is cited in the tracker to confirm the mechanisms are safety-distinct rather than merely different by degree.",
        "evidence_tier": "clinical",
        "relevance": 7,
        "note": "Comparator safety signal for a mechanistically related but non-identical drug class; not evidence about PTC518's own off-target profile.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "wtHTT haploinsufficiency risk at high-dose non-allele-selective HTT lowering, precedent from tominersen/GENERATION HD1",
        "authors": "named in h087 tracker evidence_against",
        "year": None,
        "journal": "named in tracker rationale, not independently re-verified this run",
        "key_finding": "The tracker's own strongest caution against h087: PTC518, like tominersen, lowers wtHTT alongside mHTT, and GENERATION HD1's dose-dependent worsening at high tominersen exposure is the field's clearest precedent that non-allele-selective lowering carries a real dose ceiling -- PIVOT-HD's ~40% lowering may sit below the threshold where this risk manifests, but no PTC518-specific wtHTT safety margin study is cited.",
        "evidence_tier": "clinical",
        "relevance": 8,
        "note": "This is a mechanism-class risk shared with every non-allele-selective HTT lowering approach in the tracker (h032 tominersen), not a PTC518-specific finding.",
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

# Composite score components, derived independently this run from h087's own
# tracker rationale (added 2026-07-16, score 73, with both evidence_for and
# evidence_against already populated -- no absent evidence_against gap to
# flag here, unlike h009/h147/h148/h149) and the existing run_experiment_26
# script's PUBMED_QUERIES/prompt block, under the same 0.40/0.35/0.25
# Evidence/Feasibility/Novelty weighting used across this loop's backlog
# sweep (Experiments #146-#159).
#
# Evidence scores the highest of any hypothesis in this loop's backlog to
# date: PIVOT-HD is a completed human Phase 1b trial with two aligned CSF
# biomarkers (mHTT, NfL) and dose-proportional PK/PD, all HD-specific --
# unlike h149 (cross-disease Parkinson's biomarker data) or h050 (an
# unverified-PMID animal claim), h087's clinical evidence is both HD-specific
# and already advanced to Phase 2 on its strength. Capped below a
# near-maximum score because the mechanism is non-allele-selective (shares
# tominersen's wtHTT depletion risk) and no PTC518-specific transcriptome-wide
# off-target splicing dataset is cited to rule out a branaplam-like signal.
#
# Feasibility scores strong: oral once-daily dosing, already in Phase 2,
# avoids clinic-administered intrathecal injections entirely -- the same
# practical-access advantage this tracker credits h149's ambroxol with, but
# here paired with an HD-specific (not cross-disease) efficacy signal.
# Capped for the unresolved wtHTT dose-ceiling question and the absence of a
# PTC518-specific hepatotoxicity/off-target monitoring dataset from Phase 1b.
#
# Novelty scores moderate: confirmed h087 is the tracker's only
# pseudoexon-NMD mechanism (mechanistically distinct from every ASO, RNAi,
# CRISPRi, and the different splicing event targeted by h023 SKY-0515), but
# capped because "lower HTT non-selectively" as a therapeutic strategy is
# already well represented in the tracker (h032 tominersen, h056 ALN-HTT02)
# and PTC518 does not solve the shared wtHTT-depletion problem, only the
# delivery-route problem.
EVIDENCE_SCORE = 76
FEASIBILITY_SCORE = 72
NOVELTY_SCORE = 58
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
        "# Experiment #160: Oral Pseudoexon-NMD Splice Modification Gets Its Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #247's honest note named `#26` "
        "(`run_experiment_26_oral_splice_modifier_htt_lowering.py`) as the "
        "next candidate after the `#76`-`#88` backlog sweep closed and the "
        "`#12`/`#13`/`#14`/`#18`/`#22` gap review completed (Experiment "
        "#159). Unlike most scripts in this backlog, `#26` does not raise "
        "an `ImportError` -- it runs to completion -- but every PubMed "
        "E-utilities call fails with a 403 proxy error (the same network "
        "constraint confirmed in every run since #104) and every LLM call "
        "reports \"LLM not available (expected in cloud)\", so its output "
        "report's Key Findings section is a permanent placeholder "
        "(\"staged for Jetson Ollama run — findings pending\") rather than "
        "a real analysis. That placeholder output was generated and then "
        "discarded this run rather than carded into the site, consistent "
        "with this backlog's standard of only publishing experiments with "
        "real, itemized findings (the same standard applied to every "
        "#144-#159 conversion).",
        "",
        "This run also confirmed `h087` in `data/hypotheses_tracker.json` "
        "on `main` still refers to PTC518, matching `#26`'s own docstring "
        "exactly. Open PR #263 (`claude/vibrant-rubin-uiosq3`, unrelated to "
        "this loop's `auto/improve-*` branch) proposes reusing the `h087` "
        "slot for a different drug and mechanism entirely (divalent siRNA "
        "MSH3+HTT co-silencing) and has not merged as of this run — if it "
        "merges as written, it would overwrite PTC518's `h087` entry with "
        "an unrelated hypothesis, a genuine tracker-ID collision. This run "
        "does not touch PR #263 or the tracker file; it is flagged below "
        "for a human maintainer, and this experiment is written against "
        "`main`'s current, unambiguous `h087` (PTC518).",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run (same constraint as every experiment since #104) — every "
        "citation below is carried forward verbatim from h087's own "
        "tracker rationale (added 2026-07-16) and its existing script's "
        "`PUBMED_QUERIES`/prompt block, not independently re-confirmed "
        "against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "PTC518 stabilizes a cryptic pseudoexon within HTT pre-mRNA "
        "intronic sequence. The pseudoexon carries a premature termination "
        "codon that, once included in the mature transcript, triggers "
        "nonsense-mediated decay (NMD) — degrading the aberrant HTT mRNA "
        "before it is translated. Because the pseudoexon lies in intronic "
        "sequence shared by both alleles, the mechanism lowers mutant and "
        "wildtype HTT together (non-allele-selective), unlike h084 "
        "(WVE-003, which uses a SNP to target the mutant allele "
        "selectively). The drug is dosed orally once daily, avoiding the "
        "clinic-administered intrathecal injections required by every ASO "
        "in the tracker (h014, h026, h032, h084).",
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
        "\"PTC518\", \"pseudoexon\", \"nonsense-mediated decay\", \"NMD\", "
        "\"branaplam\", \"LMI070\", \"Votoplam\", and \"splice modifier\" — "
        "no matches were found for any of these terms. All HD-specific "
        "literature evidence in this report comes from h087's pre-existing "
        "tracker entry and its script's `PUBMED_QUERIES`/prompt block, not "
        "a fresh corpus search that found anything new this run.",
        "",
        "## Relationship to other tracked HTT-lowering hypotheses",
        "",
        "h087 is confirmed the tracker's only pseudoexon-NMD mechanism. It "
        "is mechanistically distinct from every ASO (h014 HTT1a, h026 "
        "VO659, h084 WVE-003 — allele-selective via SNP rs362331), every "
        "RNAi agent (h056 ALN-HTT02), the CRISPRi silencer (h086), and the "
        "different splicing event targeted by h023 (SKY-0515, Skyhawk "
        "Therapeutics). It shares h032's (tominersen) and h056's "
        "non-allele-selective wtHTT depletion risk profile, and shares "
        "h149's (ambroxol) oral-route practical advantage over intrathecal "
        "delivery — but unlike h149, its efficacy signal (PIVOT-HD) is "
        "HD-specific rather than borrowed from a different disease.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: PIVOT-HD Phase 1b is a completed human trial with two "
        "aligned, HD-specific CSF biomarkers (mHTT down ~40%, NfL down "
        "significantly) and dose-proportional PK/PD — the strongest "
        "HD-specific clinical evidence base of any hypothesis in this "
        "loop's backlog sweep to date.",
        "- -8: Non-allele-selective lowering carries the same wtHTT "
        "haploinsufficiency risk that GENERATION HD1 (tominersen) showed "
        "can manifest at high exposure; no PTC518-specific dose-ceiling "
        "study is cited to bound this risk.",
        "- -6: No transcriptome-wide off-target splicing dataset for "
        "PTC518 itself is cited in the tracker, leaving the field's "
        "branaplam neuropathy precedent as an analogy rather than a "
        "direct comparison.",
        "- +16: Oral once-daily dosing already in Phase 2, avoiding "
        "clinic-administered intrathecal injections entirely — a "
        "practical-access advantage on par with h149's ambroxol, here "
        "paired with an HD-specific rather than cross-disease efficacy "
        "signal.",
        "- Novelty scored at 58: confirmed the tracker's only "
        "pseudoexon-NMD mechanism and mechanistically distinct from every "
        "other tracked HTT-lowering approach, but capped because "
        "non-selective HTT lowering as a strategy is already well "
        "represented in the tracker (h032, h056) and PTC518 solves the "
        "delivery-route problem, not the shared wtHTT-depletion problem.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or "
        "Open Targets access this run (same constraint as every experiment "
        "since #104) — every citation above is carried forward from h087's "
        "tracker rationale and its existing script's `PUBMED_QUERIES`/"
        "prompt block, not independently re-confirmed against a primary "
        "source this run.",
        "- PIVOT-HD's ~40% CSF mHTT reduction is a biomarker result, not a "
        "clinical (motor/cognitive/functional) endpoint — Phase 2 has not "
        "yet reported.",
        "- No PTC518-specific wtHTT dose-safety margin or transcriptome-wide "
        "off-target splicing dataset is cited in the tracker; both are "
        "flagged here as open questions rather than resolved by this "
        "report.",
        "- Open PR #263 proposes reusing the `h087` tracker slot for an "
        "unrelated hypothesis (divalent siRNA MSH3+HTT co-silencing) and "
        "has not merged — if it merges as written it will collide with "
        "PTC518's `h087` entry that this report is based on; flagged for a "
        "human maintainer, not resolved by this run.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h087 closes the last remaining pre-#76 broken-script gap this "
        "loop's backlog sweep identified after Experiment #159 (`#12`, "
        "`#13`, `#14`, `#18`, `#22` all already had coverage or open PRs "
        "elsewhere; `#26` was the sixth and final candidate). Its evidence "
        "base is the strongest HD-specific clinical signal reviewed in "
        "this entire backlog sweep — a completed Phase 1b trial with two "
        "aligned CSF biomarkers — but the mechanism's non-allele-selective "
        "wtHTT depletion risk and the absence of a PTC518-specific "
        "off-target splicing dataset keep this hypothesis below the "
        "sweep's ceiling. This experiment closes the gap between h087's "
        "genuine, non-fallback tracker score (73, added 2026-07-16) and a "
        "proper standalone, itemized composite score and literature "
        "review.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_26_oral_splice_modifier_htt_lowering.py` script as "
        "designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Identify and independently verify a PTC518-specific "
        "transcriptome-wide off-target splicing dataset, if one exists, to "
        "directly compare against branaplam's neuropathy-associated "
        "splicing profile rather than relying on mechanism-class analogy.",
        "3. Track PIVOT-HD Phase 2's clinical (not just biomarker) "
        "endpoints once reported.",
        "4. Flag to a human maintainer that PR #263 would overwrite this "
        "report's `h087` (PTC518) tracker entry with an unrelated "
        "hypothesis (divalent siRNA MSH3+HTT co-silencing) if merged as "
        "written — this is a tracker-ID collision, not a duplicate "
        "hypothesis, and needs a maintainer decision on renumbering one of "
        "the two.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 160,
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
            "h087, closing the final unaddressed gap in the pre-#76 "
            "broken/placeholder-script backlog left by the original "
            "run_experiment_26_oral_splice_modifier_htt_lowering.py "
            "script, which runs without an ImportError but produces only "
            "placeholder findings in this cloud sandbox (no PubMed, no "
            "Ollama). Flags an open tracker-ID collision risk: PR #263 "
            "proposes reusing the h087 slot for an unrelated hypothesis "
            "(divalent siRNA MSH3+HTT co-silencing) and has not merged."
        ),
    }

    with open("../data/experiment_160_oral_splice_modifier_h087_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_160_oral_splice_modifier_h087_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #160 complete. Composite score: {score}/100")
    print("Report -> data/experiment_160_oral_splice_modifier_h087_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
