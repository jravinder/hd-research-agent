"""Execute the actual notebook parser without downloading a model or calling APIs."""

import ast
import json
import re
import unittest
from unittest.mock import Mock
from pathlib import Path


NOTEBOOK = Path(__file__).resolve().parents[1] / "notebooks/gemma4_hd_research.ipynb"


def notebook_sources():
    notebook = json.loads(NOTEBOOK.read_text())
    return ["".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
            for cell in notebook["cells"] if cell["cell_type"] == "code"]


class NotebookToolProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = next(s for s in notebook_sources() if "def _parse_tool_call(" in s)
        node = next(n for n in ast.parse(source).body
                    if isinstance(n, ast.FunctionDef) and n.name == "_parse_tool_call")
        namespace = {"json": json, "re": re}
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(NOTEBOOK), "exec"), namespace)
        cls.parse = staticmethod(namespace["_parse_tool_call"])

    def test_nested_args_from_documented_protocol(self):
        call = {"tool": "search_papers", "args": {"query": "somatic CAG", "top_k": 3}}
        self.assertEqual(self.parse(json.dumps(call)), [{"name": call["tool"], "args": call["args"]}])

    def test_nested_objects_arrays_and_escaped_braces(self):
        args = {"query": 'quoted "{tool}"', "filters": {"labels": ["a", "b"]}}
        self.assertEqual(self.parse(json.dumps({"tool": "lookup", "args": args})),
                         [{"name": "lookup", "args": args}])

    def test_fenced_json_and_surrounding_prose(self):
        self.assertEqual(self.parse('Search first.\n```json\n{"tool":"search_papers","args":{"query":"HTT"}}\n```'),
                         [{"name": "search_papers", "args": {"query": "HTT"}}])

    def test_no_call_for_plain_answer_or_incomplete_json(self):
        self.assertEqual(self.parse("Here is the research summary."), [])
        self.assertEqual(self.parse('{"tool":"search_papers","args":'), [])

    def test_invalid_argument_shapes_are_rejected(self):
        for args in (None, [], "HTT", 42):
            with self.subTest(args=args):
                self.assertEqual(self.parse(json.dumps({"tool": "lookup", "args": args})), [])

    def test_invalid_tool_names_are_rejected(self):
        for tool in (None, [], {}, "", "  ", 12):
            with self.subTest(tool=tool):
                self.assertEqual(self.parse(json.dumps({"tool": tool, "args": {}})), [])

    def test_missing_args_means_no_arguments(self):
        self.assertEqual(self.parse('{"tool":"get_latest_papers"}'),
                         [{"name": "get_latest_papers", "args": {}}])

    def test_only_first_valid_allowed_call_is_returned(self):
        text = '{"tool":"unknown","args":{}}\n{"tool":"lookup","args":{}}\n{"tool":"lookup","args":{"n":2}}'
        self.assertEqual(self.parse(text, allowed_tools={"lookup"}), [{"name": "lookup", "args": {}}])

    def test_empty_allowlist_rejects_all_calls(self):
        self.assertEqual(self.parse('{"tool":"lookup","args":{}}', allowed_tools=set()), [])

    def test_nested_data_object_is_not_executed_as_call(self):
        self.assertEqual(self.parse('{"example":{"tool":"lookup","args":{}}}'), [])

    def test_malformed_outer_object_does_not_expose_nested_call(self):
        self.assertEqual(self.parse('{"example":{"tool":"lookup","args":{}}'), [])

    def test_all_code_cells_parse_without_execution(self):
        for source in notebook_sources():
            ast.parse(source)

    def test_kaggle_adapter_parses_calls_with_the_available_registry(self):
        source = next(s for s in notebook_sources() if "def ask_with_tools(" in s)
        node = next(n for n in ast.parse(source).body
                    if isinstance(n, ast.FunctionDef) and n.name == "ask_with_tools")
        namespace = {"USE_KAGGLE": True, "_TOOL_PROTOCOL": "test protocol",
                     "_parse_tool_call": self.parse,
                     "ask": lambda *a, **k: '{"tool":"search_papers","args":{"query":"HTT"}}'}
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(NOTEBOOK), "exec"), namespace)
        tools = [{"name": "search_papers", "description": "Search saved papers",
                  "parameters": {"properties": {"query": {"type": "string"}}}}]
        _, calls = namespace["ask_with_tools"]("Find HTT evidence", tools)
        self.assertEqual(calls, [{"name": "search_papers", "args": {"query": "HTT"}}])
        self.assertEqual(namespace["ask_with_tools"]("Find HTT evidence", [])[1], [])

    def test_turn_limit_composes_instead_of_returning_call_json(self):
        source = next(s for s in notebook_sources() if "def run_agent(" in s)
        nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)
                 and n.name in ("run_agent", "_format_tool_result")]
        compose = Mock(return_value="Saved research summary")
        dispatch = Mock(return_value={"result": "Saved passage"})
        namespace = {"ask_with_tools": Mock(return_value=(
            '{"tool":"lookup","args":{}}', [{"name": "lookup", "args": {}}])),
            "ask": compose, "dispatch": dispatch, "TOOLS": [],
            "SYSTEM_PROMPT": "Research only", "MAX_TURNS": 3}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(NOTEBOOK), "exec"), namespace)
        result = namespace["run_agent"]("Research question", verbose=False)
        self.assertEqual(result["answer"], "Saved research summary")
        self.assertEqual(dispatch.call_count, 3)
        compose.assert_called_once()
        self.assertEqual(len(result["tool_results"]), 3)


if __name__ == "__main__":
    unittest.main()
