"""
Experiment #142: MLH3 / MutLgamma Nick-Endonuclease Inhibition -- Blocking
the Initiating Incision Step of Somatic CAG Repeat Expansion in HD
Hypothesis h073: MLH3 (MutLgamma) endonuclease inhibitors (NTRC compound
series / selective MLH3 endonuclease inhibitors)

Research question: does blocking the MLH1-MLH3 (MutLgamma) nick-endonuclease
-- the enzyme that makes the first incision in a CAG repeat loop during
aberrant mismatch repair -- represent a druggable, mechanistically distinct
intervention point in HD's somatic-CAG-expansion pathway?

Why this hypothesis, why now: of the 177 hypotheses in the tracker, h073
was one of only three (with h019 and h030) that had never been mentioned
by name in any prior experiment script or report -- the tracker holds five
somatic-CAG-expansion / MMR-pathway hypotheses in total (h013 MutSbeta
recognition, h062 FAN1 protective arm, h067 + h072 MutLbeta/POLD1 gap-fill,
already scored head-to-head in Experiment #131) and h073 was the one
missing node: the MutLgamma nick-initiation step, upstream of gap-fill and
downstream of recognition.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint documented in every run since
#104). Evidence below is drawn from the citations already present in h073's
own tracker entry. One PMID (42436050, the 2026 MMR-in-HD review) is
independently verifiable elsewhere in this repo (it is also h073's tracker
source and is referenced in data/loop_log.md). The Pinto/Loupe mouse
knockout studies and the GeM-HD Consortium GWAS citations named in the
tracker's rationale are carried forward as named studies without a
independently-verified PMID, because this sandbox has no PubMed access to
re-check them this run -- flagged explicitly in Honest limitations below
rather than assigning them a false PMID.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_142"
HYPOTHESIS_ID = "h073"
DRUG_CLASS = "MLH3 (MutLgamma) endonuclease inhibitors -- NTRC compound series"
TARGET = "MLH3 / MutLgamma (MLH1-MLH3 complex) nick-endonuclease -- the initiating incision step of somatic CAG repeat expansion in HD striatal neurons"

PAPERS = [
    {
        "pmid": "42436050",
        "title": "Targeting DNA mismatch repair in Huntington's disease",
        "authors": "2026 review",
        "year": 2026,
        "journal": "review (h073's own tracker source; also cited in this repo's loop_log.md)",
        "key_finding": "Directly names MLH3/MutLgamma endonuclease inhibition as a near-term therapeutic strategy for blocking somatic CAG expansion, alongside the MSH3, FAN1, and PMS1/POLD1 strategies already covered by Experiments #111, #122, and #131.",
        "evidence_tier": "review",
        "relevance": 8,
        "note": "The only citation in this report independently checkable against other repo data (it is h073's own tracker source). Its status as a synthesis/review paper -- not a primary dataset -- is reflected in the lower tier weight applied below.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "MLH3-deficient mice show reduced somatic CAG expansion (named in h073's tracker rationale as Pinto et al. / Loupe et al.)",
        "authors": "Pinto et al. / Loupe et al.",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Tracker rationale states MLH3 endonuclease activity is required for somatic CAG expansion in HD mouse models, with MLH3-deficient mice showing dramatically reduced expansion.",
        "evidence_tier": "animal",
        "relevance": 7,
        "note": "This sandbox has no PubMed access this run (same constraint as every prior experiment since #104), so this citation is carried forward from the tracker's own rationale rather than independently re-confirmed. Treated as animal-tier genetic-knockout evidence, not primary-source-checked -- see Honest limitations.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "MLH3 variants significantly modify HD age at onset independently of CAG length (GeM-HD Consortium GWAS)",
        "authors": "GeM-HD Consortium",
        "year": None,
        "journal": "named in tracker rationale as GeM-HD Consortium GWAS (2019, 2023), no PMID re-verified this run",
        "key_finding": "Human genetic modifier evidence: MLH3 variants associate with HD age-at-onset timing independently of CAG repeat length, per the tracker's cited GeM-HD Consortium GWAS work.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "Same PubMed-access constraint as above. The GeM-HD Consortium's 2019 Cell paper is well-established in this field for MSH3/FAN1/MLH1 modifier loci; this report does not claim independent verification that MLH3 specifically reached genome-wide significance in a checked primary source this run.",
    },
    {
        "pmid": "no PMID -- chemical probe stage",
        "title": "NTRC compound series -- first-generation selective MLH3 endonuclease inhibitors",
        "authors": "Netherlands Cancer Institute (NKI), CHDI Foundation-supported",
        "year": None,
        "journal": "chemical probe report, no clinical or published in vivo HD data disclosed",
        "key_finding": "First-generation selective small-molecule MLH3 endonuclease inhibitors reported as chemical probes, per h073's tracker rationale; demonstrated target engagement in HD cell models is asserted but not sourced to a specific publication in the tracker entry.",
        "evidence_tier": "chemistry",
        "relevance": 6,
        "note": "The only named compound series for this target -- gives h073 a real chemical starting point unlike some tracker hypotheses with no compound at all, but chemical-probe stage means no PK, no safety data, and no disclosed lead-optimization or IND timeline.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "review": 0.55, "chemistry": 0.35}

# Composite score components.
#
# Calibrated against Experiment #131's already-scored MMR/gap-fill family
# comparators for the same somatic-CAG-expansion pathway: h067 (POLD1/MutLbeta
# protein disruption, Evidence 50 / Feasibility 30 / Novelty 40 -> 40.5) had
# concrete human LOF variant effect sizes (20-year onset delay, n=3) but zero
# compound; h072 (RGT-0474060, Evidence 48 / Feasibility 62 / Novelty 55 ->
# 54.7) had NHP dosing data and an active IND-enabling program; h063
# (Polbeta/BER, Evidence 30 / Feasibility 48 / Novelty 62 -> 44.3) targeted an
# independent repair pathway with an oncology repurposing precedent.
#
# h073 sits evidentially below h067 -- its mouse-knockout and GWAS citations
# are carried from the tracker without this run's own PubMed re-verification,
# a materially weaker evidentiary footing than h067's directly-quoted effect
# sizes -- but above zero, since a named compound series (NTRC) exists.
# Feasibility sits above h067 (no compound at all) but well below h072's
# IND-enabling NHP program, reflecting NTRC's chemical-probe-only stage plus
# the tracker's flagged meiotic-recombination/fertility liability. Novelty is
# the highest of the family: MLH3/MutLgamma nick-initiation is the one node
# on this pathway that had never been scored in any prior experiment.
EVIDENCE_SCORE = 46
FEASIBILITY_SCORE = 36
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
        "# Experiment #142: MLH3 / MutLγ Nick-Endonuclease Inhibition — Blocking the Initiating Incision Step of Somatic CAG Repeat Expansion in HD",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Of the tracker's 177 hypotheses, h073 was one of only three "
        "(alongside h019 and h030) that had never been named in any prior "
        "experiment script or report. The tracker holds five hypotheses "
        "targeting somatic CAG repeat expansion through the DNA mismatch "
        "repair (MMR) pathway: h013 (somatic CRISPR editing of Msh3, the "
        "MutSβ recognition step), h062 (FAN1 pathway stabilizers, the "
        "protective arm that counteracts expansion), h067 and h072 "
        "(POLD1/MutLβ and RGT-0474060, both acting on the downstream "
        "gap-fill step, already scored head-to-head in Experiment #131), "
        "and h073 — the missing node until this run: MutLγ (MLH1-MLH3) "
        "nick-endonuclease inhibition, the step that makes the initiating "
        "incision between MutSβ recognition and gap-fill synthesis.",
        "",
        "**Why this differs from Experiment #131's family:** #131 compared "
        "three strategies all acting at or downstream of the gap-fill step "
        "(h072 RNA-level PMS1 depletion, h067 protein-level MutLβ/POLD1 "
        "disruption, h063 an orthogonal BER pathway). This experiment is "
        "the first to score the nick-initiation step itself — mechanistically "
        "positioned between h013's recognition step and h067/h072's "
        "gap-fill step, on the critical path that both of those steps "
        "depend on.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run, the same constraint documented in every "
        "experiment since #104. h073's tracker rationale cites specific "
        "mouse-knockout and GWAS studies (named as Pinto et al. / Loupe "
        "et al. and the GeM-HD Consortium) that this report was not able "
        "to independently re-verify against a primary source this run — "
        "they are carried forward as tracker-sourced citations, not "
        "re-confirmed ones, and flagged again below rather than assigned "
        "a fabricated PMID.",
        "",
        "## Mechanism",
        "",
        "Somatic CAG repeat expansion in HD proceeds through a multi-step "
        "aberrant mismatch-repair cycle. MutSβ (MSH2-MSH3) first recognizes "
        "a slipped-strand CAG hairpin loop (the step h013 targets). MutLγ "
        "(the MLH1-MLH3 heterodimer) is then recruited and provides the "
        "nick-endonuclease activity that makes the first incision in the "
        "complementary strand near the loop. That nick is the entry point "
        "for gap-fill synthesis by POLD1 (the step h067 and h072 target), "
        "which extends the repeat by one or more CAG units per cycle. "
        "Without MutLγ-mediated nicking, the downstream gap-fill/ligation "
        "cycle has no primer site to act on — making MLH3 inhibition a "
        "block on the pathway's gating event rather than either its "
        "recognition step or its extension step.",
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
        "## Drug candidate summary",
        "",
        "**NTRC compound series** (Netherlands Cancer Institute, "
        "CHDI Foundation-supported): the only named compound series "
        "targeting this node. Described in the tracker as first-generation "
        "selective MLH3 endonuclease inhibitors at chemical-probe stage — "
        "no disclosed PK, safety, or lead-optimization data, and no "
        "clinical or IND timeline of any kind. This distinguishes h073 "
        "from h067 (no compound of any kind exists for POLD1/MutLβ), but "
        "places it well behind h072 (RGT-0474060, which already has NHP "
        "dosing data and an active IND-enabling program per Experiment "
        "#131).",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: MLH3/MutLγ nick-initiation is the one node on the somatic-CAG-expansion pathway that had never been scored in any prior experiment — the highest novelty of the five-hypothesis MMR family, positioned on the critical path between h013's recognition step and h067/h072's already-scored gap-fill step.",
        "- +12: A named compound series (NTRC) exists with asserted HD cell-model target engagement, giving this hypothesis a real chemical starting point that h067 (POLD1/MutLβ) entirely lacks.",
        "- -22: This report could not independently re-verify the mouse-knockout and GeM-HD GWAS citations named in h073's tracker rationale against a primary source this run (no PubMed access) — a materially weaker evidentiary footing than h067's directly-quoted human effect sizes (20-year onset delay, n=3, p=1x10^-5) or h072's NHP dosing data, both confirmed in Experiment #131's own literature review.",
        "- -18: NTRC compounds remain at chemical-probe stage with no disclosed PK, safety, lead-optimization, or IND timeline of any kind — behind h072's active IND-enabling program, though still ahead of h067's total absence of a compound.",
        "- -12: The tracker's own evidence_against flags a genuine mechanistic liability unique to this target among the MMR family scored so far: MLH3 is essential for meiotic recombination, so systemic inhibition carries a theoretical fertility and cancer-risk liability requiring CNS-selective or tissue-restricted delivery for safe chronic dosing — a constraint h072's RNA-level, more selective depletion approach was not flagged with to the same degree.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint "
        "as every experiment since #104) — the mouse-knockout and GeM-HD "
        "GWAS citations in this report are carried forward from h073's "
        "own tracker rationale, not independently re-confirmed against a "
        "primary source. Only PMID 42436050 (the 2026 MMR review) is "
        "independently checkable elsewhere in this repo.",
        "- No specific inhibitor within the NTRC series is named, dosed, "
        "or characterized beyond \"chemical probe stage\" in any source "
        "available to this report — there is no PK, selectivity, or "
        "safety data to evaluate.",
        "- MLH3's role in meiotic recombination and canonical genome-wide "
        "MMR means systemic inhibition carries a real, mechanistically "
        "grounded fertility and genome-instability liability, not a "
        "hypothetical one — the same category of concern already noted "
        "for MSH3-directed strategies (h013) targeting the same pathway.",
        "- This report does not attempt to re-rank h013, h062, h067, or "
        "h072 — those stand as already scored in Experiments #111, #122, "
        "and #131. h073 is presented on its own footing as the newly "
        "covered fifth node of the same pathway.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "MLH3/MutLγ nick-endonuclease inhibition closes a real gap in the "
        "tracker's somatic-CAG-expansion coverage: it is the pathway's "
        "gating incision step, mechanistically distinct from recognition "
        "(h013) and gap-fill (h067, h072), and the only one of the five "
        "MMR-family hypotheses that had never been scored until this run. "
        "Its composite score lands between h067's 40.5 (strong human "
        "genetics, zero compound) and h072's 54.7 (weaker evidence, "
        "IND-enabling compound) — a fair reflection of a target with a "
        "real chemical probe series but no independently re-verified "
        "primary evidence and no disclosed path to a clinical candidate.",
        "",
        "Recommended next steps:",
        "1. Independently verify the Pinto et al. / Loupe et al. mouse-"
        "knockout citation and the GeM-HD Consortium's MLH3 GWAS finding "
        "against primary sources once PubMed access is restored, since "
        "this report's evidence score rests on tracker-carried citations "
        "rather than this run's own literature check.",
        "2. Test whether any disclosed NTRC compound shows selectivity for "
        "MutLγ's nick-endonuclease activity over MLH1-PMS2 (MutLα) "
        "canonical mismatch repair — the same selectivity concern already "
        "flagged for MSH3-directed strategies on this pathway.",
        "3. Given h073, h067, and h072 all converge on the same MutL-"
        "family mechanism, a future run should score whether MLH3 "
        "inhibition and MutLβ/POLD1 disruption (h067) are redundant "
        "(both blocking the same downstream consequence) or complementary "
        "(nicking vs. gap-fill are sequential, not parallel, steps).",
        "4. Prioritize combination modeling with h013 (MutSβ/Msh3 "
        "editing) over monotherapy, since MutLγ nicking has no substrate "
        "to act on once MutSβ recognition is already blocked — the two "
        "steps are sequential dependencies, not independent targets.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 142,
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

    with open("../data/experiment_142_mlh3_mutlgamma_nick_endonuclease_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_142_mlh3_mutlgamma_nick_endonuclease_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #142 complete. Composite score: {score}/100")
    print("Report -> data/experiment_142_mlh3_mutlgamma_nick_endonuclease_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
