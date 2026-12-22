"""Round 23 regressions for published copy and wiki compilation."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('wiki_compiler_r23', ROOT / 'src/agents/wiki_compiler.py')
wiki = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(wiki)


class Round23Tests(unittest.TestCase):
    def test_homepage_and_landscape_avoid_unreviewed_claims(self):
        home = (ROOT / 'index.html').read_text()
        landscape = (ROOT / 'landscape.html').read_text()
        self.assertIn('Research funding moves studies forward.', home)
        self.assertNotIn('Your participation directly accelerates', home)
        self.assertNotIn('Research funding saves lives', home)
        for unsupported in ('TRACK-HD data (30K patients)', '98% Failure Rate',
                            '30K patients globally in studies',
                            'HD affects ~30K people in the US'):
            self.assertNotIn(unsupported, landscape)

    def test_wiki_keeps_drugless_hypotheses_and_registry_ids(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / 'data'
            output = root / 'wiki'
            data.mkdir()
            output.mkdir()
            (data / 'experiments.json').write_text(json.dumps([
                {'id': 'EXP-003-GEMMA', 'results': 'data/experiment_003_gemma4_results.json'},
                {'id': 'EXP-004', 'results': 'data/experiment_004_somatic_cag_results.json'},
            ]))
            (data / 'experiment_003_gemma4_results.json').write_text(json.dumps({
                'synthesis': {'new_hypotheses': [{
                    'hypothesis': 'A testable mechanism', 'score': 91,
                    'based_on_papers': ['12345'],
                }]}, 'papers_analyzed': 1,
            }))
            (data / 'experiment_004_somatic_cag_results.json').write_text('{}')
            (data / 'hypotheses_tracker.json').write_text('{"hypotheses": []}')
            with patch.object(wiki, 'DATA_DIR', data), patch.object(wiki, 'WIKI_DIR', output):
                wiki.compile_hypotheses()
                wiki.compile_methods()
            hypotheses = (output / 'hypotheses.md').read_text()
            methods = (output / 'methods.md').read_text()
            self.assertIn('Mechanistic Hypotheses (No Drug Proposed)', hypotheses)
            self.assertIn('A testable mechanism', hypotheses)
            self.assertIn('Papers: 12345', hypotheses)
            self.assertIn('EXP-003-GEMMA', hypotheses)
            self.assertIn('| EXP-003-GEMMA |', methods)
            self.assertIn('| EXP-004 |', methods)
            self.assertNotIn('EXP-003_GEMMA4', methods)


    def test_wiki_targets_use_registry_ids(self):
        # r23 review: compile_targets still made IDs from file names.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data, output = root / 'data', root / 'wiki'
            data.mkdir()
            output.mkdir()
            (data / 'experiments.json').write_text(json.dumps([
                {'id': 'EXP-003-GEMMA', 'results': 'data/experiment_003_gemma4_results.json'}]))
            (data / 'experiment_003_gemma4_results.json').write_text(json.dumps({
                'analyses': [{'pmid': '1', 'analysis': {'targets': ['HTT']}}]}))
            with patch.object(wiki, 'DATA_DIR', data), patch.object(wiki, 'WIKI_DIR', output):
                rows = wiki.compile_targets()
            self.assertEqual(rows[0]['experiments'], ['EXP-003-GEMMA'])

    def test_pin_script_restores_validation_after_a_reviewed_page_edit(self):
        spec = importlib.util.spec_from_file_location('pin_r23', ROOT / 'scripts/pin_reviewed_sources.py')
        pin = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pin)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'data').mkdir()
            registry = (ROOT / 'data/experiments.json').read_text()
            (root / 'data/experiments.json').write_text(registry)
            page = 'experiment-12.html'
            (root / page).write_text((ROOT / page).read_text() + '\n<!-- reviewed edit -->\n')
            self.assertEqual(pin.pin([page], root=root), [page])
            text = (root / 'data/experiments.json').read_text()
            self.assertNotEqual(text, registry)
            self.assertEqual(len(text.splitlines()), len(registry.splitlines()))  # Only hashes changed.
            import hashlib
            digest = hashlib.sha256((root / page).read_bytes()).hexdigest()
            self.assertIn(f'"{page}": "{digest}"', text)

if __name__ == '__main__':
    unittest.main()
