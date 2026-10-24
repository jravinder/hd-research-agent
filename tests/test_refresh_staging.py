"""A refresh's staged tree must retain the inputs of its generated workspace."""

import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from publications import build_workspace, workspace_bytes, write_workspace


class RefreshStagingTests(unittest.TestCase):
    def test_clean_checkout_keeps_refreshed_corpus_and_workspace_consistent(self):
        workflow = (ROOT / '.github/workflows/daily-update.yml').read_text()
        commands = [shlex.split(line.strip()) for line in workflow.splitlines()
                    if line.strip().startswith('git add ')]
        self.assertEqual(len(commands), 1, 'Exercise the actual refresh staging command')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'working'
            clean = Path(directory) / 'clean'
            (root / 'data').mkdir(parents=True)
            clean.mkdir()

            def save(name, value):
                (root / 'data' / name).write_text(json.dumps(value), encoding='utf-8')

            def git(*args):
                subprocess.run(['git', *args], cwd=root, check=True, capture_output=True)

            save('experiments.json', [])
            save('knowledge_base.json', {'chunks': []})
            save('corpus.json', {'papers': {'1': {'pmid': '1'}}})
            save('data.json', {})
            save('preprints.json', {})
            save('archived_science.json', {'reviewed': 'original'})
            (root / 'index.html').write_text('<!doctype html>')
            write_workspace(root)
            git('init', '-q')
            git('add', '.')

            # The scout updates both its standalone corpus and embedded snapshot.
            refreshed = {'papers': {'1': {'pmid': '1'}, '2': {'pmid': '2'}}}
            save('corpus.json', refreshed)
            save('data.json', {'paper_scout_corpus': refreshed})
            indexed = {'built': '2026-10-24T00:00:00', 'papers': {'2': {'pmid': '2'}},
                       'chunks': [{'pmid': '2', 'pmcid': 'PMC2', 'section': 'Methods',
                                   'text': 'New indexed methods passage'}]}
            save('knowledge_base.json', indexed)
            write_workspace(root)
            save('unreviewed.json', {'must_not_publish': True})
            save('analysis_log.json', {'must_not_publish': True})
            save('experiment_999_results.json', {'must_not_publish': True})
            save('archived_science.json', {'reviewed': 'unrelated local modification'})
            subprocess.run(commands[0], cwd=root, check=True, capture_output=True)
            git('checkout-index', '--all', f'--prefix={clean}/')

            self.assertEqual((clean / 'data/research_workspace.json').read_bytes(),
                             workspace_bytes(build_workspace(clean)),
                             'Staged workspace must match staged source inputs')
            self.assertEqual(json.loads((clean / 'data/corpus.json').read_text()), refreshed)
            self.assertEqual(json.loads((clean / 'data/knowledge_base.json').read_text()), indexed)
            self.assertEqual(json.loads((clean / 'data/data.json').read_text())['paper_scout_corpus'],
                             refreshed)
            self.assertFalse((clean / 'data/unreviewed.json').exists(),
                             'Do not fix omitted inputs by staging all research outputs')
            self.assertFalse((clean / 'data/analysis_log.json').exists())
            self.assertFalse((clean / 'data/experiment_999_results.json').exists())
            self.assertEqual(json.loads((clean / 'data/archived_science.json').read_text()),
                             {'reviewed': 'original'}, 'Tracked science edits are not daily outputs')


if __name__ == '__main__':
    unittest.main()
