"""Label a piece of evidence by what kind of study it came from, and by whether
a trial actually met its endpoint.

Two failures we found by hand on 2026-12-27, reading the twelve never-run
experiments, both of which this pipeline would otherwise repeat:

1. Toxin-model work gets read as HD evidence. A large share of apparent "HD
   neuroprotection" is a compound protecting rats against 3-nitropropionic or
   quinolinic acid, an acute chemical lesion rather than the HD mutation. Those
   papers and knock-in mouse papers carried the same weight here.

2. A missed endpoint becomes a positive finding within two citations. The SIGNAL
   trial of pepinemab missed both of its coprimary endpoints (PMID 35941373) and
   is summarised in a later review as showing treatment benefits. A scorer that
   reads an abstract for direction of effect records that as a win. One-sided p
   values do the same thing more quietly: p = 0.028 one-sided is about 0.056
   two-sided, which is the conventional threshold missed, not met.

Nothing here scores anything. It reports what kind of evidence a text is, so the
caller can hold a score back and the site can show a reader where a claim comes
from.
"""

import re

# Most specific first: a paper that uses a toxin in a genetic model should read
# as the genetic one, so genetic patterns are tested before toxin patterns.
HUMAN_TRIAL = re.compile(
    r"randomi[sz]ed|placebo-controlled|phase (?:1|2|3|i{1,3})\b|double-blind|"
    r"crossover trial|participants were (?:randomly )?assigned|clinicaltrials\.gov|\bNCT\d{8}\b",
    re.I)
HUMAN_TISSUE = re.compile(
    r"post-?mortem|postmortem|autops|patient brain|brain of patients|"
    r"HD patients|gene (?:expansion )?carriers|premanifest|pre-?symptomatic carriers|"
    r"cerebrospinal fluid of|patient fibroblasts|patient-derived",
    re.I)
GENETIC_MODEL = re.compile(
    r"\bR6/[12]\b|\bR6/1\b|\bzQ175\b|\bQ175\b|\bYAC128\b|\bBACHD\b|\bN171-82Q\b|"
    r"\bHdh\w*Q\d+|knock-?in mice|transgenic (?:mouse|mice|model|flies|Drosophila)|"
    r"\bSTHdh\b|polyglutamine[- ]expressing|mutant huntingtin[- ]expressing|"
    r"\bQ\d{2,3}\b mice|HD mouse model|mouse model of Huntington",
    re.I)
TOXIN_MODEL = re.compile(
    r"3-?nitropropionic|\b3-?NPA?\b|quinolinic acid[- ]injur|quinolinic acid[- ]inject|"
    r"intrastriatal injection of quinolinic|malonate lesion|excitotoxic lesion|"
    r"\b6-?OHDA\b|\bMPTP\b|\bMPP\+",
    re.I)
CELL_OR_INVITRO = re.compile(
    r"\bin vitro\b|cell line|\bHEK[- ]?293\b|\bSH-?SY5Y\b|\bN2A\b|\bBV-?2\b|"
    r"primary (?:cortical|striatal) neurons|organoid|induced pluripotent|\biPSC\b",
    re.I)
ORGANISM_MODEL = re.compile(r"C\.? elegans|Caenorhabditis|zebrafish|\byeast\b|Saccharomyces", re.I)
REVIEW = re.compile(
    r"\bthis review\b|\bwe review\b|in this review|narrative review|systematic review|"
    r"meta-analys|\breviewed\b.{0,30}\bliterature\b|an overview of",
    re.I)

MODEL_LABELS = {
    "human_trial": "human trial",
    "human_tissue": "human tissue or patients",
    "genetic_model": "genetic HD model",
    "toxin_model": "toxin model, not the HD mutation",
    "organism_model": "simple organism model",
    "cell_line": "cells in culture",
    "review": "review, not primary data",
    "unknown": "model type not identified",
}

# Evidence that must not drive a score up on its own.
WEAK_FOR_SCORING = {"toxin_model", "review", "unknown"}


def model_type(text: str) -> str:
    """What kind of study this text describes. Never raises; 'unknown' when unclear."""
    text = str(text or "")
    if not text.strip():
        return "unknown"
    if HUMAN_TRIAL.search(text):
        return "human_trial"
    if HUMAN_TISSUE.search(text):
        return "human_tissue"
    if GENETIC_MODEL.search(text):
        return "genetic_model"
    if TOXIN_MODEL.search(text):
        return "toxin_model"
    if ORGANISM_MODEL.search(text):
        return "organism_model"
    if CELL_OR_INVITRO.search(text):
        return "cell_line"
    if REVIEW.search(text):
        return "review"
    return "unknown"


# "did not meet its prespecified coprimary endpoints" stacks qualifiers, so the
# words between the verb and "primary" are matched loosely rather than listed.
MISSED_ENDPOINT = re.compile(
    r"(?:did not|didn't|failed to) meet [\w\s,-]{0,40}?(?:co-?)?primary|"
    r"not meet the [\w\s,-]{0,40}?(?:co-?)?primary|"
    r"no significant (?:treatment )?(?:effect|difference|benefit|improvement)|"
    r"did not (?:significantly )?(?:differ|improve)|"
    r"primary (?:end ?point|outcome)s? (?:was|were) not (?:met|achieved)|"
    r"neither primary end ?point|"
    r"nonsignificant|non-significant",
    re.I)
MET_ENDPOINT = re.compile(
    r"(?<!not )met (?:its |the )?(?:prespecified |pre-specified |co-?)?primary (?:end ?point|outcome)|"
    r"primary (?:end ?point|outcome)s? (?:was|were) met|"
    r"the trial met its primary",
    re.I)
WORSE_ON_DRUG = re.compile(
    r"was associated with worse|worse scores|accelerated (?:cognitive )?decline|"
    r"indicating disease worsening|is detrimental to patients|worsened by",
    re.I)
ONE_SIDED = re.compile(r"one-sided\s*P|one-sided\s*p[\s=<]|\(one-sided", re.I)
HAS_TRIAL_ENDPOINT = re.compile(r"end ?point|outcome measure|primary outcome", re.I)


def endpoint_status(text: str) -> str:
    """'missed', 'worse_on_drug', 'met', 'reported' or 'not_a_trial'.

    'reported' means a trial is described but the abstract does not say plainly
    whether its primary endpoint was met, which is itself worth showing.
    """
    text = str(text or "")
    if WORSE_ON_DRUG.search(text):
        return "worse_on_drug"
    if MISSED_ENDPOINT.search(text):
        return "missed"
    if MET_ENDPOINT.search(text):
        return "met"
    if HUMAN_TRIAL.search(text) or HAS_TRIAL_ENDPOINT.search(text):
        return "reported"
    return "not_a_trial"


ENDPOINT_LABELS = {
    "missed": "trial missed its primary endpoint",
    "worse_on_drug": "patients did worse on the drug",
    "met": "trial met its primary endpoint",
    "reported": "trial result, endpoint status unclear in the abstract",
    "not_a_trial": "",
}


def one_sided_p(text: str) -> bool:
    """True when a p value is reported one-sided, which halves the apparent threshold."""
    return bool(ONE_SIDED.search(str(text or "")))


def describe(text: str) -> dict:
    """The full label set for one piece of evidence."""
    kind = model_type(text)
    endpoint = endpoint_status(text)
    # An abstract that reports a trial endpoint is a trial, whatever else its
    # wording did or did not match.
    if kind == "unknown" and endpoint != "not_a_trial":
        kind = "human_trial"
    return {
        "model_type": kind,
        "model_label": MODEL_LABELS[kind],
        "endpoint_status": endpoint,
        "endpoint_label": ENDPOINT_LABELS[endpoint],
        "one_sided_p": one_sided_p(text),
    }


def supports_a_rise(text: str) -> tuple[bool, str]:
    """Whether this text may drive a hypothesis score upward, and why not when not.

    A toxin-model paper, a review, an unidentified study, a trial that missed its
    endpoint and a trial where patients did worse can all read as positive to a
    model summarising direction of effect. None of them may raise a score alone.
    """
    label = describe(text)
    endpoint = label["endpoint_status"]
    if endpoint in {"missed", "worse_on_drug"}:
        return False, ENDPOINT_LABELS[endpoint]
    if label["one_sided_p"] and endpoint != "met":
        return False, "p value reported one-sided"
    if label["model_type"] in WEAK_FOR_SCORING:
        return False, MODEL_LABELS[label["model_type"]]
    return True, ""
