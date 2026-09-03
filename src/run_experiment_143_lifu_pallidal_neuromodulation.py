"""
Experiment #143: Low-Intensity Focused Ultrasound (LIFU) Pallidal
Neuromodulation -- Scoring HD's First Non-Pharmacological Hypothesis
Hypothesis h030: LIFU pallidal neuromodulation (NCT07513844)

Research question: does non-invasive transcranial ultrasound neuromodulation
of the globus pallidus represent a viable symptomatic intervention for HD
chorea, and how should a device-based, non-pharmacological approach be
scored against the tracker's overwhelmingly drug/gene-therapy/cell-therapy
hypothesis set?

Why this hypothesis, why now: Run #222's own "Honest note for a future run"
named h019 and h030 as the tracker's only two hypotheses with zero
experiment-script or report coverage under any h-number. Checking h019
first (Rifaximin / gut-brain axis) found it is already substantively
covered -- Experiment #9 (June 2026) scored rifaximin, sodium butyrate, and
gut-brain mHTT propagation in detail, just without tagging the h019 ID
explicitly, which is why the ID-matching audit missed it. h030 (LIFU
pallidal neuromodulation), by contrast, has no overlap with any prior
report -- a direct text search across all 142 prior experiment reports for
"LIFU", "focused ultrasound", "pallidal", "globus pallidus", and
"neuromodulation" returned zero matches. This is a genuinely new gap, not
a tagging omission.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint confirmed again this run via
data_fetcher.py's connection errors on all four sources). Evidence below is
drawn from citations already present in h030's own tracker entry (NCT07513844
is a public ClinicalTrials.gov registration, independently checkable without
PubMed). The local 22-paper corpus (data/papers_full.json) was searched for
ultrasound/pallidal/neuromodulation terms and returned zero matches -- this
report does not claim literature coverage beyond the tracker's own citations.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_143"
HYPOTHESIS_ID = "h030"
DRUG_CLASS = "Low-Intensity Focused Ultrasound (LIFU) pallidal neuromodulation -- non-invasive transcranial device, not a drug"
TARGET = "Globus pallidus (GPi) / basal ganglia motor circuit -- non-invasive transcranial acoustic neuromodulation of the HD chorea circuit"

PAPERS = [
    {
        "pmid": "NCT07513844",
        "title": "Optimizing Parameters of Low-Intensity Focused Ultrasound for Pallidal Modulation",
        "authors": "ClinicalTrials.gov registration",
        "year": 2026,
        "journal": "public trial registry (independently checkable without PubMed access)",
        "key_finding": "First LIFU trial specifically targeting the pallidum in HD, currently recruiting. Explicitly a parameter-optimization study, not a controlled efficacy trial -- it establishes dosing/targeting feasibility, not therapeutic benefit.",
        "evidence_tier": "clinical",
        "relevance": 6,
        "note": "The only source in this report independently verifiable without PubMed access -- it is a public trial registry entry, not a journal article requiring PubMed lookup. Its relevance is capped at 6/10 because a parameter-optimization trial provides feasibility signal, not efficacy evidence.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "GPi inhibition via DBS reduces HD chorea (named in h030's tracker rationale as published case series)",
        "authors": "unnamed case series, per tracker rationale",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Deep brain stimulation targeting GPi has been reported to reduce chorea in HD case series, establishing that circuit-level pallidal inhibition is a mechanistically valid intervention point -- LIFU is proposed as the non-invasive analog of the same target.",
        "evidence_tier": "clinical",
        "relevance": 5,
        "note": "This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so this citation is carried forward from the tracker's own rationale rather than independently re-confirmed against a specific case series. DBS-for-HD-chorea is a well-established clinical practice pattern in this field, but this report does not claim to have re-checked a specific primary source this run.",
    },
    {
        "pmid": "no PMID -- cross-indication device evidence",
        "title": "LIFU neuromodulation validated in essential tremor (FDA-cleared) and functional neurological disorders",
        "authors": "named in tracker rationale as an established cross-indication precedent",
        "year": None,
        "journal": "regulatory precedent (FDA clearance), not a single publication",
        "key_finding": "Transcranial LIFU neuromodulation is a mature, FDA-cleared technique for essential tremor and has published use in functional neurological disorders -- the device modality itself is de-risked, independent of whether it works for HD specifically.",
        "evidence_tier": "device-precedent",
        "relevance": 6,
        "note": "This is evidence for the safety and technical maturity of the LIFU modality in general, not for its efficacy in HD. Treated as a distinct, lower-weighted evidence tier from clinical HD-specific data because it transfers modality risk but not disease-specific efficacy.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "review": 0.55, "device-precedent": 0.45, "chemistry": 0.35}

# Composite score components.
#
# h030 has no same-modality comparator already scored in this tracker -- it
# is, per its own tracker entry, "the first non-pharmacological hypothesis"
# among 177 (h001-h029 preceding it are drugs, gene therapy, or cell
# therapy). So this score is calibrated against the tracker's general
# composite-scored band for hypotheses with real-but-incomplete evidence
# (Experiment #131's family: h067 40.5, h072 54.7, h063 44.3; Experiment
# #142's h073 45.5) rather than against a same-modality sibling.
#
# Evidence sits in the low-to-mid range: NCT07513844 is real and recruiting
# but explicitly parameter-optimization only (no efficacy data yet), and
# the DBS-analog and cross-indication precedents are carried from the
# tracker's own rationale without this run's independent re-verification --
# comparable evidentiary footing to h073 (45.5) but for different reasons
# (device-precedent breadth vs. a single review-plus-genetics citation).
# Feasibility sits above the family average: the underlying device
# technology is FDA-cleared and mature for a different indication (unlike
# h073's chemical-probe-only NTRC series), and a trial is already actively
# recruiting -- but HD's shifting GPi role across disease stages
# (hyperactive/choreic early, hypokinetic/rigid late) and the need for
# patient-specific neuronavigation targeting keep it well short of a
# turnkey intervention. Novelty is the highest of any hypothesis scored so
# far in this tracker: it is not just a new target within the drug/gene/
# cell-therapy space, but an entirely different intervention modality --
# device-based, symptomatic, and BBB-independent -- filling a category gap
# rather than a mechanistic gap.
EVIDENCE_SCORE = 42
FEASIBILITY_SCORE = 52
NOVELTY_SCORE = 72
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
        "# Experiment #143: Low-Intensity Focused Ultrasound (LIFU) Pallidal Neuromodulation — Scoring HD's First Non-Pharmacological Hypothesis",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #222's audit of the tracker's 177 hypotheses against every "
        "prior experiment script and report found only two hypotheses "
        "with zero coverage under their own h-number: h019 (Rifaximin / "
        "gut-brain axis) and h030 (LIFU pallidal neuromodulation). "
        "Checking h019 first found that it is not actually a gap in "
        "substance — Experiment #9 (June 2026) already scored rifaximin, "
        "sodium butyrate, and gut-to-brain mHTT propagation in detail, it "
        "simply predates the tracker's h-number tagging convention and so "
        "was invisible to an ID-matching search. h030 has no such overlap: "
        "a text search for \"LIFU\", \"focused ultrasound\", \"pallidal\", "
        "\"globus pallidus\", and \"neuromodulation\" across all 142 prior "
        "experiment reports returned zero matches. This experiment closes "
        "the genuine gap.",
        "",
        "h030 is also structurally different from every hypothesis scored "
        "so far in this tracker: h001-h029 (and the great majority of "
        "h031-h182) are drugs, gene therapies, or cell therapies. h030 is "
        "the tracker's first device-based, non-pharmacological "
        "intervention — it does not lower mHTT, does not cross the "
        "blood-brain barrier (it does not need to), and targets a motor "
        "circuit symptom (chorea) rather than the underlying proteinopathy "
        "or genetic cause.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run, the same constraint documented in every "
        "experiment since #104 (confirmed again this run via "
        "data_fetcher.py's connection errors on all four data sources). "
        "h030's tracker rationale cites a DBS-for-chorea case series and "
        "cross-indication LIFU precedents (essential tremor, functional "
        "neurological disorders) that this report was not able to "
        "independently re-verify against a primary source this run — "
        "carried forward as tracker-sourced citations, flagged again "
        "below. Only NCT07513844, a public ClinicalTrials.gov "
        "registration, is independently checkable without PubMed access.",
        "",
        "## Mechanism",
        "",
        "HD chorea (involuntary, dance-like movements) arises from "
        "dysregulated basal ganglia motor circuit output, with the "
        "globus pallidus interna (GPi) acting as a key output node. "
        "Pharmacological chorea treatments (e.g. VMAT2 inhibitors, "
        "antipsychotics) work by depleting or blocking dopaminergic "
        "signaling upstream of this circuit. Deep brain stimulation "
        "(DBS) targeting the GPi directly modulates the circuit's output "
        "electrically and has been reported to reduce chorea in case "
        "series, but requires invasive electrode implantation. LIFU "
        "delivers focused acoustic energy transcranially to reversibly "
        "excite or inhibit a targeted brain region (here, the GPi) "
        "without surgery, without crossing the blood-brain barrier as a "
        "molecule, and without systemic drug exposure — making it "
        "mechanistically a non-invasive substitute for the DBS circuit "
        "target, not a substitute for any drug mechanism in the tracker.",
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
        "\"ultrasound\", \"LIFU\", \"pallid\", \"neuromodulat\", \"deep "
        "brain stim\", \"DBS\", \"focused ultrasound\", and \"globus "
        "pallidus\" — zero matches. The local full-text corpus has no "
        "coverage of this intervention category; all literature evidence "
        "in this report comes from h030's pre-existing tracker entry and "
        "the public NCT07513844 registration, not a fresh corpus search "
        "that found anything new.",
        "",
        "## Device/intervention summary",
        "",
        "**LIFU pallidal neuromodulation** (device, not a compound): "
        "the modality itself is de-risked — FDA-cleared for essential "
        "tremor and used in functional neurological disorders — so the "
        "open question for HD is not device safety but (1) whether GPi "
        "modulation produces the same chorea benefit non-invasively that "
        "DBS produces invasively, and (2) how targeting parameters should "
        "shift as HD progresses from an early GPi-hyperactive "
        "(choreic) state to a late GPi-hypoactive (rigid/dystonic) state "
        "— a complication with no pharmacological analog in this tracker. "
        "NCT07513844 is a parameter-optimization trial, not yet an "
        "efficacy trial, so no HD-specific outcome data exists yet.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +22: h030 is the tracker's first non-pharmacological, device-based hypothesis among 177 entries — the highest novelty scored in this tracker so far, filling a modality gap rather than a mechanistic gap within the drug/gene/cell-therapy space that h001-h029 and nearly all of h031-h182 occupy.",
        "- +14: The underlying LIFU device technology is FDA-cleared and clinically mature for a different indication (essential tremor), and NCT07513844 is an actively recruiting real-world trial — a materially stronger feasibility footing than a chemical-probe-stage compound like h073's NTRC series (Experiment #142).",
        "- +10: GPi is a clinically validated circuit target — DBS-for-chorea is an established (if invasive) practice pattern, giving LIFU a plausible mechanistic rationale rather than a speculative one.",
        "- -20: NCT07513844 is explicitly parameter-optimization only, not a controlled efficacy trial — no HD-specific outcome data exists yet, and this report could not independently re-verify the DBS-chorea case series or cross-indication LIFU precedents named in h030's tracker rationale against a primary source this run (no PubMed access).",
        "- -12: HD's progressive striatal degeneration means the GPi's functional role shifts across disease stages (hyperactive/choreic early, hypokinetic/rigid late), so any effective targeting protocol would need to adapt over time — a complexity with no equivalent in a single-mechanism drug hypothesis.",
        "- -8: LIFU is symptomatic only — it does not lower mHTT, slow neurodegeneration, or address the underlying genetic cause, and (unlike a drug or gene therapy) its effects are transient, requiring repeated sessions with durability of benefit unknown in HD.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as "
        "every experiment since #104, reconfirmed this run via "
        "data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, "
        "HDBuzz, and Open Targets) — the DBS-chorea case series and "
        "cross-indication LIFU precedents in this report are carried "
        "forward from h030's own tracker rationale, not independently "
        "re-confirmed against a primary source. Only NCT07513844, a "
        "public trial registry entry, is independently checkable without "
        "PubMed.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "has zero coverage of ultrasound, pallidal, or neuromodulation "
        "terms — this report's literature base does not include any "
        "fresh corpus finding, only the tracker's pre-existing citations.",
        "- No specific LIFU device, acoustic parameters, or dosing "
        "protocol is named in any source available to this report beyond "
        "\"parameter-optimization\" — there is no efficacy, safety-in-HD, "
        "or durability data to evaluate yet.",
        "- This report does not compare h030 against any pharmacological "
        "chorea-management hypothesis elsewhere in the tracker; it is "
        "scored on its own footing as a structurally distinct, "
        "device-based modality, not ranked against drug alternatives for "
        "the same symptom.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "LIFU pallidal neuromodulation closes a real gap in the tracker's "
        "hypothesis coverage — not a mechanistic gap within the drug "
        "pipeline, but a modality gap: it is the tracker's only "
        "non-pharmacological, device-based, symptomatic-circuit "
        "intervention among 177 hypotheses. Its composite score reflects "
        "that combination directly: the highest novelty of any hypothesis "
        "scored in this tracker, above-average feasibility thanks to an "
        "already-FDA-cleared device platform and an actively recruiting "
        "trial, but evidence held back by the trial's parameter-only "
        "scope and this report's inability to independently re-verify the "
        "tracker's cited DBS and cross-indication precedents this run.",
        "",
        "Recommended next steps:",
        "1. Independently verify the DBS-for-HD-chorea case series and "
        "the cross-indication LIFU precedents (essential tremor, "
        "functional neurological disorders) named in h030's tracker "
        "rationale against primary sources once PubMed access is "
        "restored.",
        "2. Track NCT07513844's results once its parameter-optimization "
        "phase completes — this is the first data point that would move "
        "h030 from feasibility evidence to actual HD-specific efficacy "
        "evidence.",
        "3. Because h030 is symptomatic-only, a future run should model "
        "it explicitly as a combination-therapy candidate (chorea "
        "management alongside a disease-modifying hypothesis elsewhere "
        "in the tracker) rather than as a monotherapy competing with "
        "mHTT-lowering or gene-therapy approaches on the same axis.",
        "4. If a future run identifies other non-pharmacological "
        "hypotheses (e.g. lifestyle, exercise, or additional device-based "
        "interventions), score them against h030 as the tracker's first "
        "same-modality comparator, the way h073 was scored against "
        "h067/h072 in Experiment #142.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 143,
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

    with open("../data/experiment_143_lifu_pallidal_neuromodulation_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_143_lifu_pallidal_neuromodulation_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #143 complete. Composite score: {score}/100")
    print("Report -> data/experiment_143_lifu_pallidal_neuromodulation_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
