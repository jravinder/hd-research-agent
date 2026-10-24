"""Guard against unsupported assurance in the target and introductory pages."""
from pathlib import Path
from html.parser import HTMLParser
import json
import unittest
from test_experiment_9_claims import VisibleReport

ROOT = Path(__file__).resolve().parents[1]


class ArchiveRows(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.rows = []
        self.row = None
        self.cell = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        if tag == 'tr' and dict(attrs).get('data-target'):
            self.row = [dict(attrs)['data-target']]
        if self.row is not None and tag == 'td':
            self.cell = ''

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data

    def handle_endtag(self, tag):
        if tag == 'td' and self.cell is not None:
            self.row.append(int(self.cell.strip()))
            self.cell = None
        if tag == 'tr' and self.row is not None:
            self.rows.append(self.row)
            self.row = None


class TargetGuideClaimsTests(unittest.TestCase):
    def test_archived_counts_and_score_match_original_artifact(self):
        source = (ROOT / 'targets.html').read_text()
        data = json.loads((ROOT / 'data/experiment_004_somatic_cag_results.json').read_text())
        rows = ArchiveRows(source).rows
        self.assertEqual(len(rows), 5)
        self.assertEqual({row[0] for row in rows}, {'MSH3', 'FAN1', 'PMS1', 'MLH1', 'LIG1'})
        for target, mentions, pmids in rows:
            matching = [row for row in data['analyses'] if target in (row.get('analysis') or {}).get('targets_discussed', [])]
            self.assertEqual(mentions, len(matching), target)
            self.assertEqual(pmids, len({str(row['pmid']) for row in matching}), target)
        candidate = data['synthesis']['drug_candidates_ranked'][0]
        self.assertEqual(candidate['drug'], 'siRNA/shRNA targeting MSH3')
        self.assertIn(f"saved model score: {candidate['confidence']}/100, uncalibrated", source)

    def section(self, target):
        sections = VisibleReport((ROOT / 'targets.html').read_text()).sections_with_id(target)
        self.assertEqual(len(sections), 1)
        return sections[0]

    def test_each_profile_has_a_local_primary_source_and_study_scope(self):
        for target, pmid, study in [('msh3', '38267530', 'mice'), ('fan1', '38607933', 'genetic'),
                                    ('pms1', '38609352', 'engineered cell'), ('mlh1', '41480639', 'in vitro'),
                                    ('lig1', '41770933', 'knock-in mice')]:
            with self.subTest(target=target):
                section = self.section(target)
                self.assertIn('https://pubmed.ncbi.nlm.nih.gov/' + pmid + '/', section['links'])
                self.assertIn(study, section['text'])
                self.assertIn('limit', section['text'])

    def test_msh3_does_not_hide_the_unchanged_aggregate_result(self):
        self.assertIn('aggregates remained unchanged', self.section('msh3')['text'])

    def test_lig1_association_is_not_a_drug_effect(self):
        section = self.section('lig1')['text']
        for term in ('association', 'k845n', 'k843n', 'not a drug result'):
            self.assertIn(term, section)

    def test_no_unmaintained_development_forecasts_or_druggability_ranking(self):
        source = (ROOT / 'targets.html').read_text()
        for old_claim in ('Druggability', 'FIH</span> 2027', 'IND</span> 2026',
                          'Papers mentioning:', 'No clinical candidates yet', 'validated mechanism',
                          'Natural genetic variants in these genes delay HD onset by 6-8 years'):
            self.assertNotIn(old_claim, source)
        self.assertIn('datetime="2026-10-24"', source)

    def test_model_metrics_are_separate_and_traceable(self):
        archive = self.section('target-archive')
        self.assertIn('research.html?experiment=EXP-004-V2', archive['links'])
        self.assertIn('data/experiment_004_somatic_cag_results.json', archive['links'])
        self.assertIn('repeated pmids', archive['text'])
        self.assertIn('not independent studies', archive['text'])
        for target in ('msh3', 'fan1', 'pms1', 'mlh1', 'lig1'):
            self.assertNotIn('90/100', self.section(target)['text'])

    def test_targets_are_not_presented_as_validated_treatments(self):
        source = (ROOT / 'targets.html').read_text()
        self.assertNotIn('The 5 validated', source)
        self.assertIn('Research hypotheses, not validated treatments', source)
        self.assertNotIn('90/100 confidence', source)
        self.assertIn('saved model score: 90/100, uncalibrated', source)

    def test_pms1_does_not_guarantee_cancer_safety(self):
        source = (ROOT / 'targets.html').read_text()
        self.assertNotIn('to avoid cancer risk', source)
        self.assertIn('long-term safety require evaluation', source)
        self.assertIn('does not establish cancer safety', source)

    def test_guide_does_not_guarantee_hallucination_free_answers(self):
        source = (ROOT / 'guide.html').read_text()
        self.assertNotIn('real sources, not hallucinations', source)
        self.assertIn('can still make unsupported statements', source)
        self.assertIn('Check the cited passages', source)


if __name__ == '__main__':
    unittest.main()
