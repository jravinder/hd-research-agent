"""Round 24 regressions for wiki methods data shapes."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import sys

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('wiki_compiler_r24', ROOT / 'src/agents/wiki_compiler.py')
wiki = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(wiki)
sys.path.insert(0, str(ROOT / 'src'))
import build_site


class WikiMethodsTests(unittest.TestCase):
    def test_paper_list_is_counted_without_dumping_paper_objects(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / 'data'
            output = root / 'wiki'
            data.mkdir()
            output.mkdir()
            (data / 'experiment_010_results.json').write_text(json.dumps({
                'papers_analyzed': [
                    {'pmid': '123', 'abstract': 'Private source text'},
                    {'pmid': '456', 'abstract': 'More source text'},
                ],
            }))
            with patch.object(wiki, 'DATA_DIR', data), patch.object(wiki, 'WIKI_DIR', output):
                rows = wiki.compile_methods()
            methods = (output / 'methods.md').read_text()
            self.assertEqual(rows[0]['papers'], 2)
            self.assertIn('| 2 |', methods)
            self.assertNotIn('Private source text', methods)
            self.assertNotIn('More source text', methods)

    def test_daily_catalog_reports_any_failed_subtask(self):
        for failed_index in range(4):
            with self.subTest(failed_index=failed_index):
                results = [SimpleNamespace(returncode=7 if i == failed_index else 0)
                           for i in range(4)]
                with patch.object(build_site.subprocess, 'run', side_effect=results) as run:
                    self.assertEqual(build_site.run_daily_catalog_jobs(), 7)
                self.assertEqual(run.call_count, 4)


if __name__ == '__main__':
    unittest.main()
