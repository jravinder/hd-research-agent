"""Offline citation-grounding regressions for #350."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "api"))
import chat
from test_chat_security import request


PMID = "12345678"
UNSUPPORTED = "87654321"
GENERATED = "Synthetic model conclusion"


def paper(pmid=PMID, **overrides):
    return {"pmid": pmid, "title": "Retrieved paper", "section": "Results",
            "text": "Retrieved passage for this request.", "source_kind": "full_text",
            **overrides}


class ExtractPmidTests(unittest.TestCase):
    def test_explicit_citation_forms_accept_positive_one_to_nine_digit_ids(self):
        for pmid in ("1", "123", PMID, "999999999"):
            for citation in (f"[{pmid}]", f"[PMID {pmid}]", f"PMID: {pmid}",
                             f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"):
                with self.subTest(citation=citation):
                    self.assertEqual(chat.extract_pmids("Evidence " + citation + "."), [pmid])

    def test_leading_zero_ids_are_normalized(self):
        for citation in ("[012345678]", "[PMID 012345678]", "PMID: 012345678",
                         "https://pubmed.ncbi.nlm.nih.gov/012345678/"):
            with self.subTest(citation=citation):
                self.assertEqual(chat.extract_pmids(citation), [PMID])

    def test_invalid_ids_are_not_partially_matched(self):
        for pmid in ("0", "000", "1234567890", "-123", "12.3"):
            for citation in (f"[{pmid}]", f"[PMID {pmid}]", f"PMID: {pmid}",
                             f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"):
                with self.subTest(citation=citation):
                    self.assertEqual(chat.extract_pmids(citation), [])

    def test_trials_years_and_unmarked_numbers_are_not_pmids(self):
        text = "In 2026, NCT12345678 and [NCT12345678] enrolled 12345678 participants."
        self.assertEqual(chat.extract_pmids(text), [])

    def test_grouped_citations_extract_every_id(self):
        for citation in ("[PMID 123, 456]", "[123; PMID 456]"):
            with self.subTest(citation=citation):
                self.assertEqual(chat.extract_pmids(citation), ["123", "456"])


class ChatGroundingTests(unittest.TestCase):
    def agent(self, answer, result=None, history=None, tool="search_papers"):
        calls = [{"name": tool, "args": {}}]
        turns = [(answer, [])] if result is None else [("", calls), (answer, [])]
        with patch.object(chat, "ask_with_tools", side_effect=turns), \
                patch.object(chat, "ask") as forced, \
                patch.object(chat, "dispatch", return_value=result) as dispatch:
            out = chat.run_agentic("Summarize the research", history=history)
        forced.assert_not_called()
        if result is None:
            dispatch.assert_not_called()
        else:
            dispatch.assert_called_once()
        return out

    def assert_fallback(self, out):
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertNotIn(GENERATED, out["response"])
        self.assertTrue(out["response"].strip())

    def test_unsupported_pmid_discards_generated_prose(self):
        out = self.agent(f"{GENERATED} [{UNSUPPORTED}].", {"results": [paper()]})
        self.assert_fallback(out)
        self.assertNotIn(UNSUPPORTED, {s.get("pmid") for s in out["sources"]})

    def test_supported_bare_and_prefixed_citations_are_accepted(self):
        for citation in (f"[{PMID}]", f"[PMID {PMID}]"):
            with self.subTest(citation=citation):
                answer = f"{GENERATED} {citation}."
                out = self.agent(answer, {"results": [paper()]})
                self.assertEqual(out["answer_status"], "complete")
                self.assertEqual(out["response"], answer)
                self.assertIn(PMID, {s.get("pmid") for s in out["sources"]})

    def test_one_supported_citation_does_not_excuse_an_unsupported_one(self):
        self.assert_fallback(self.agent(
            f"{GENERATED} [{PMID}] [{UNSUPPORTED}].", {"results": [paper()]}))

    def test_grouped_unknown_second_id_rejects_generated_answer(self):
        for citation in (f"[PMID {PMID}, {UNSUPPORTED}]",
                         f"[{PMID}; PMID {UNSUPPORTED}]"):
            with self.subTest(citation=citation):
                self.assert_fallback(self.agent(
                    f"{GENERATED} {citation}.", {"results": [paper()]}))

    def test_errored_result_rows_cannot_ground_an_answer(self):
        result = {"error": "Retrieval failed", "results": [paper()]}
        for answer in (f"{GENERATED} [{PMID}].", f"{GENERATED} without citations."):
            with self.subTest(answer=answer):
                out = self.agent(answer, result)
                self.assert_fallback(out)
                self.assertEqual(out["sources"], [])

    def test_malformed_result_containers_are_not_evidence(self):
        for result in ([], [paper()], "invalid result", 42,
                       {"results": paper()}, {"results": PMID},
                       {"papers": paper()}, {"experiments": "EXP-011"},
                       {"experiment_findings": paper()}):
            with self.subTest(result=result):
                out = self.agent(f"{GENERATED} [{PMID}].", result)
                self.assert_fallback(out)
                self.assertEqual(out["sources"], [])

    def test_empty_error_and_experiment_rows_do_not_become_paper_evidence(self):
        rows = [None, "invalid row", 42, {}, {"pmid": PMID},
                {"pmid": PMID, "title": " ", "text": "", "summary": "\t"},
                paper(error="Row retrieval failed"),
                paper(source_kind="experiment_result"),
                paper(source_kind="experiment_report")]
        for row in rows:
            for cited in (False, True):
                with self.subTest(row=row, cited=cited):
                    answer = GENERATED + (f" [{PMID}]." if cited else ".")
                    out = self.agent(answer, {"results": [row]})
                    self.assert_fallback(out)
                    self.assertEqual(out["sources"], [])

    def test_nonpaper_tools_require_meaningful_records(self):
        cases = (
            ("get_clinical_trials", "trials", [
                {"nct_id": "NCT12345678"}, {"title": "Trial"},
                {"nct_id": "12345678", "title": "Trial"}]),
            ("check_drug_trials", "matches", [
                {"drug": "Synthetic drug"}, {"verdict": "no_trials_found"},
                {"drug": "Synthetic drug", "verdict": "unrecognized"}]),
            ("get_target_info", "matches", [
                {"symbol": "HTT"}, {"role": "Target role"}]),
        )
        for tool, field, rows in cases:
            for container in ("invalid", {}, [None], [{}], *([row] for row in rows)):
                with self.subTest(tool=tool, container=container):
                    self.assert_fallback(self.agent(
                        GENERATED + ".", {field: container}, tool=tool))

    def test_valid_drug_and_target_records_support_uncited_answers(self):
        cases = [
            ("check_drug_trials", {"drug": "Synthetic drug", "verdict": verdict})
            for verdict in ("in_hd_trials", "drug_in_other_trials", "no_trials_found")
        ] + [
            ("get_target_info", {"symbol": "HTT", key: value})
            for key, value in (("role", "Target role"), ("full_name", "Huntingtin"),
                               ("score", 0.7))
        ]
        for tool, row in cases:
            with self.subTest(tool=tool, row=row):
                out = self.agent(GENERATED + ".", {"matches": [row]}, tool=tool)
                self.assertEqual(out["answer_status"], "complete")
                self.assertEqual(out["response"], GENERATED + ".")
                self.assert_fallback(self.agent(
                    GENERATED + ".", {"matches": [dict(row, error="Failed")]}, tool=tool))

    def test_no_tool_cited_answer_is_rejected(self):
        self.assert_fallback(self.agent(f"{GENERATED} [{PMID}]."))

    def test_no_tool_uncited_answer_is_rejected(self):
        self.assert_fallback(self.agent(f"{GENERATED} without retrieved evidence."))

    def test_nonempty_trial_result_can_support_answer_without_pmid(self):
        answer = f"{GENERATED}: trial NCT12345678 is recruiting."
        out = self.agent(answer, {"trials": [{"nct_id": "NCT12345678",
                         "title": "Synthetic trial", "status": "RECRUITING"}]},
                         tool="get_clinical_trials")
        self.assertEqual(out["answer_status"], "complete")
        self.assertEqual(out["response"], answer)
        self.assertEqual(chat.extract_pmids(out["response"]), [])

    def test_translation_cannot_introduce_unknown_pmid_at_http_boundary(self):
        answer = f"Evidence from the retrieved paper [{PMID}]."
        translated = f"{GENERATED} introduced by translation [{UNSUPPORTED}]."
        calls = [{"name": "search_papers", "args": {"query": "research"}}]
        with patch.object(chat, "USE_SARVAM", True), \
                patch.object(chat, "detect_language", return_value="hi-IN"), \
                patch.object(chat, "sarvam_translate", side_effect=["Summarize research", translated]) as translate, \
                patch.object(chat, "ask_with_tools", side_effect=[("", calls), (answer, [])]), \
                patch.object(chat, "dispatch", return_value={"results": [paper()]}):
            status, body = request(b'{"message":"Summarize research"}')
        self.assertEqual(status, 200)
        self.assertEqual(translate.call_count, 2)
        self.assert_fallback(body)
        self.assertNotIn(UNSUPPORTED, body["response"])

    def test_translation_cannot_drop_or_change_citations_to_nonascii_digits(self):
        for citation in ("", "[\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668]"):
            with self.subTest(citation=citation):
                calls = [{"name": "search_papers", "args": {}}]
                translated = f"{GENERATED} after translation {citation}."
                with patch.object(chat, "USE_SARVAM", True), \
                        patch.object(chat, "detect_language", return_value="hi-IN"), \
                        patch.object(chat, "sarvam_translate", side_effect=["Summarize research", translated]), \
                        patch.object(chat, "ask_with_tools", side_effect=[
                            ("", calls), (f"Retrieved evidence [{PMID}].", [])]), \
                        patch.object(chat, "dispatch", return_value={"results": [paper()]}):
                    status, body = request(b'{"message":"Summarize research"}')
                self.assertEqual(status, 200)
                self.assert_fallback(body)

    def test_history_ids_are_not_current_evidence(self):
        history = [{"role": "user", "content": f"Discuss PMID: {UNSUPPORTED}"},
                   {"role": "assistant", "content": f"Earlier answer [{UNSUPPORTED}]."}]
        for result in (None, {"results": [paper()]}):
            with self.subTest(retrieved=result is not None):
                self.assert_fallback(self.agent(
                    f"{GENERATED} [{UNSUPPORTED}].", result, history=history))

    def test_experiment_findings_cannot_ground_paper_citations(self):
        for result, tool in (
            ({"experiment_findings": [paper()]}, "get_experiment_findings"),
            ({"results": [paper(source_kind="experiment_finding")]}, "search_papers"),
        ):
            with self.subTest(tool=tool):
                self.assert_fallback(self.agent(f"{GENERATED} [{PMID}].", result, tool=tool))

    def test_late_cited_paper_survives_eight_source_display_cap(self):
        rows = [paper(str(10000000 + i)) for i in range(12)]
        cited = rows[-1]["pmid"]
        out = self.agent(f"{GENERATED} [{cited}].", {"results": rows})
        self.assertEqual(out["answer_status"], "complete")
        self.assertIn(cited, {s.get("pmid") for s in out["sources"]})
        self.assertLessEqual(len(out["sources"]), 8)

    def test_more_than_eight_distinct_cited_pmids_fail_closed(self):
        rows = [paper(str(10000000 + i)) for i in range(9)]
        answer = GENERATED + " " + " ".join(f"[{row['pmid']}]" for row in rows)
        out = self.agent(answer, {"results": rows})
        self.assert_fallback(out)
        self.assertLessEqual(len(out["sources"]), 8)

    def test_repeated_citations_do_not_count_as_distinct_ids(self):
        answer = GENERATED + " " + " ".join([f"[{PMID}]"] * 9)
        out = self.agent(answer, {"results": [paper()]})
        self.assertEqual(out["answer_status"], "complete")
        self.assertEqual(out["response"], answer)

    def test_vision_applies_same_citation_grounding(self):
        for cited in (PMID, UNSUPPORTED):
            for citation in (f"[{cited}]", f"[PMID {cited}]"):
                with self.subTest(citation=citation):
                    answer = f"{GENERATED} {citation}."
                    with patch.object(chat, "dispatch", return_value={"results": [paper()]}), \
                            patch.object(chat, "ask_vision", return_value=answer):
                        out = chat.run_vision("Explain this figure", b"synthetic-image")
                    if cited == PMID:
                        self.assertEqual(out["answer_status"], "complete")
                        self.assertEqual(out["response"], answer)
                    else:
                        self.assert_fallback(out)

    def test_vision_history_cannot_supply_missing_evidence(self):
        history = [{"role": "assistant", "content": f"Previous evidence [{PMID}]."}]
        with patch.object(chat, "dispatch", return_value={"results": []}), \
                patch.object(chat, "ask_vision", return_value=f"{GENERATED} [{PMID}]."):
            out = chat.run_vision("Explain this figure", b"synthetic-image", history=history)
        self.assert_fallback(out)

    def test_vision_ignores_malformed_context_and_rows(self):
        for result in ("invalid", [paper()], {"results": paper()},
                       {"results": [None, "invalid", {"pmid": PMID}]},
                       {"results": [paper(error="Failed")]}):
            with self.subTest(result=result):
                with patch.object(chat, "dispatch", return_value=result), \
                        patch.object(chat, "ask_vision", return_value=f"{GENERATED} [{PMID}]."):
                    out = chat.run_vision("Explain figure", b"synthetic-image")
                self.assert_fallback(out)
                self.assertEqual(out["sources"], [])

    def test_vision_keeps_valid_rows_and_excludes_error_text_from_prompt(self):
        rows = [None, "invalid", paper(error="Failed", text="INVALID_CONTEXT_MARKER"), paper()]
        answer = f"{GENERATED} [{PMID}]."
        with patch.object(chat, "dispatch", return_value={"results": rows}), \
                patch.object(chat, "ask_vision", return_value=answer) as vision:
            out = chat.run_vision("Explain figure", b"synthetic-image")
        self.assertEqual(out["answer_status"], "complete")
        self.assertEqual(out["response"], answer)
        self.assertIn("Retrieved passage for this request.", vision.call_args.args[0])
        self.assertNotIn("INVALID_CONTEXT_MARKER", vision.call_args.args[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
