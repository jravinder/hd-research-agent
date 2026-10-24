"""Offline chat freshness contracts; no model or network calls."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import chat_tools as ct

UPSTASH_SEARCH = ct._upstash_search

class Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 10, 17, 12, tzinfo=timezone.utc)

class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.data = {'corpus.json': {'last_run': '2026-10-17', 'papers': {}}, 'knowledge_base.json': {}}
        p = patch.object(ct, '_load', side_effect=lambda name: self.data.get(name, {}));p.start();self.addCleanup(p.stop)
        p = patch.object(ct, 'datetime', Clock);p.start();self.addCleanup(p.stop)
        p = patch.object(ct, '_upstash_search', return_value=[]);p.start();self.addCleanup(p.stop)

    def test_partial_dates_are_ordered_without_inventing_days(self):
        self.data['corpus.json']['papers'] = {
            '1': {'date': '2026 Mar'}, '2': {'date': '2026 Sep'},
            '3': {'date': '2026 Oct'}, '4': {'date': '2026-10-16'},
            '5': {'date': '2026-10-17T01:00:00-05:00'},
            '6': {'date': '2026-10-17T02:00:00'}, '7': {'date': '2027 Jan'}}
        r = ct.get_latest_papers()
        self.assertEqual([p['pmid'] for p in r['papers']], ['5','6','4','3','2'])
        month = r['papers'][3]
        self.assertEqual(month['publication_date'], '2026 Oct')
        self.assertEqual(month['date_precision'], 'month')
        self.assertEqual(r['papers'][4]['recency'], 'overlaps_window')
        self.assertEqual(r['corpus_last_run'], '2026-10-17')

    def test_invalid_and_unknown_dates_do_not_masquerade_as_latest(self):
        self.data['corpus.json']['papers'] = {'1': {}, '2': {'date': '2026-02-30'}, '3': {'date':'2026 Smarch'}, '4':{'date':'2026'}, '5':{'date':'2026-09'}}
        r = ct.get_latest_papers(limit=8)
        self.assertEqual([p['pmid'] for p in r['papers']], ['5','4'])
        self.assertEqual(r['unknown_date_count'],3)
        self.assertEqual(r['papers'][1]['date_precision'], 'year')

    def test_semantic_results_cannot_hide_current_corpus(self):
        self.data['corpus.json']['papers'] = {'2': {'title':'HTT study','abstract':'HTT fresh abstract','date':'2026 Oct'}}
        with patch.object(ct, '_upstash_search', return_value=[{'pmid':'1','text':'HTT older passage','section':'Results','score':.9,'score_kind':'semantic_similarity'}]):
            r = ct.search_papers('HTT', top_k=2)
        self.assertEqual([p['pmid'] for p in r['results']], ['2','1'])
        self.assertEqual(r['results'][0]['source_kind'],'abstract')
        self.assertEqual(r['results'][0]['publication_date'],'2026 Oct')
        self.assertEqual(r['results'][0]['retrieval_source'],'corpus.json')
        self.assertIn('not comparable',r['ranking_note'])

    def test_merge_deduplicates_same_passage_and_obeys_limit(self):
        self.data['corpus.json']['papers'] = {'1': {'title':'HTT','abstract':'HTT same'}, '2': {'title':'HTT','abstract':'HTT new'}}
        with patch.object(ct, '_upstash_search', return_value=[{'pmid':'001','text':'HTT same','section':'abstract'}]):
            r = ct.search_papers('HTT',top_k=2)
        self.assertEqual([p['pmid'] for p in r['results']], ['1','2'])

    def test_current_trials_override_historical_absence_without_losing_history(self):
        self.data['clinical_validation.json']={'validated_at':'2026-06-30','results':{'h1':{'drug':'Testdrug','search_terms':['Testdrug'],'verdict':'no_trials_found','trials':[]}}}
        self.data['data.json']={'last_updated':'2026-10-17','source_status':{'trials':{'status':'ok','last_updated':'2026-10-17'}},'trials':[{'nct_id':'NCT00000001','title':'HD study','intervention':'Testdrug','status':'RECRUITING'}]}
        r=ct.check_drug_trials('Testdrug')
        self.assertEqual(r['matches'][0]['verdict'],'in_hd_trials')
        self.assertEqual(r['matches'][0]['evidence_as_of'],'2026-10-17')
        self.assertEqual(r['historical_matches'][0]['verdict'],'no_trials_found')
        self.assertIn('not approval',r['note'])

    def test_name_boundaries_do_not_confuse_related_drugs(self):
        self.data['data.json']={'trials':[{'nct_id':'NCT00000001','intervention':'Deutetrabenazine','title':'HD'}]}
        self.assertEqual(ct.check_drug_trials('tetrabenazine')['matches'],[])
        self.assertEqual(ct.check_drug_trials('deutetrabenazine')['matches'][0]['verdict'],'in_hd_trials')

    def test_stale_trial_timestamp_is_not_overwritten_by_global_refresh(self):
        self.data['data.json']={'last_updated':'2026-10-17','source_status':{'trials':{'status':'stale','last_updated':'2026-09-01'}},'trials':[{'nct_id':'NCT00000001','intervention':'Testdrug'}]}
        r=ct.check_drug_trials('Testdrug')
        self.assertEqual(r['matches'][0]['evidence_as_of'],'2026-09-01')
        self.assertEqual(r['trial_source_status'],'stale')

    def test_corpus_ties_favor_recent_publication_not_insertion_order(self):
        self.data['corpus.json']['papers'] = {
            '2': {'title':'HTT','abstract':'HTT old','date':'2026 Mar'},
            '3': {'title':'HTT','abstract':'HTT recent','date':'2026 Oct'}}
        with patch.object(ct, '_upstash_search', return_value=[{'pmid':'1','text':'HTT semantic'}]):
            self.assertEqual([r['pmid'] for r in ct.search_papers('HTT',top_k=2)['results']], ['2','3'])

    def test_grouped_hypothesis_does_not_infer_unverified_alias(self):
        self.data['clinical_validation.json']={'results':{'h1':{'drug':'NR / NMN','search_terms':['Nicotinamide Riboside','NR'],'verdict':'in_hd_trials','trials':[{'nct_id':'NCT00000001'}]}}}
        self.assertEqual(ct.check_drug_trials('NMN')['matches'],[])
        self.assertTrue(ct.check_drug_trials('NR')['matches'])

    def test_other_condition_trial_is_not_safety_evidence(self):
        self.data['clinical_validation.json']={'validated_at':'2026-06-30','results':{'h1':{'drug':'Testdrug','search_terms':['Testdrug'],'verdict':'drug_in_other_trials'}}}
        r=ct.check_drug_trials('Testdrug')
        self.assertIn('does not establish safety',r['matches'][0]['verdict_plain'])
        self.assertIn('not approval',r['note'])

    def test_future_and_old_dates_are_not_backfilled(self):
        self.data['corpus.json']['papers']={'1':{'date':'2026-10-18'},'2':{'date':'2025'},'3':{'date':'2026-10-17T23:00:00Z'}}
        self.assertEqual(ct.get_latest_papers()['papers'],[])
        self.assertIsNone(ct._publication_interval('2026 Oct 40'))
        self.assertEqual(ct._publication_interval('2026 October 02')[2], 'day')

    def test_keyword_fallback_also_reserves_room_for_corpus(self):
        self.data['knowledge_base.json']={'chunks':[
            {'pmid':str(i),'section':'Results','text':f'HTT assay old passage {i}'} for i in range(1,5)]}
        self.data['corpus.json']['papers']={'9':{'title':'HTT','abstract':'HTT fresh','date':'2026 Oct'}}
        self.assertEqual([r['pmid'] for r in ct.search_papers('HTT assay',top_k=2)['results']], ['1','9'])

    def test_missing_corpus_date_retains_kb_publication_date(self):
        self.data['corpus.json']['papers']={'1':{'title':'HTT'}}
        self.data['knowledge_base.json']={'papers':{'1':{'date':'2026 Sep'}},'chunks':[{'pmid':'1','section':'Results','text':'HTT assay'}]}
        self.assertEqual(ct.search_papers('HTT')['results'][0]['publication_date'],'2026 Sep')


    def test_reserved_corpus_has_one_keyword_vote_not_a_third_vote(self):
        self.data['knowledge_base.json'] = {'chunks': [
            {'pmid': str(i), 'section': 'Results', 'text': f'HTT assay old {i}'}
            for i in range(1, 5)]}
        self.data['corpus.json']['papers'] = {
            '9': {'title': 'HTT', 'abstract': 'HTT fresh', 'date': '2026 Oct'}}
        r = ct.search_papers('HTT assay', top_k=2)
        self.assertEqual([p['pmid'] for p in r['results']], ['1', '9'])
        reserved = r['results'][1]
        self.assertEqual(reserved['retrieval_methods'], ['keyword'])
        self.assertAlmostEqual(reserved['rank_score'], 1 / 65)
        self.assertNotIn('_passage_hash', reserved)
        self.assertEqual(r['selection_policy'], 'rrf_with_corpus_reservation')

    def test_shared_corpus_passage_receives_only_two_backend_votes(self):
        self.data['corpus.json']['papers'] = {
            '9': {'title': 'HTT', 'abstract': 'HTT fresh', 'date': '2026 Oct'}}
        with patch.object(ct, '_upstash_search', return_value=[
            {'pmid': '009', 'text': 'HTT fresh', 'score': .9}]):
            r = ct.search_papers('HTT', top_k=2)
        self.assertEqual(len(r['results']), 1)
        row = r['results'][0]
        self.assertEqual(row['retrieval_methods'], ['keyword', 'semantic'])
        self.assertAlmostEqual(row['rank_score'], 2 / 61)
        self.assertEqual(row['retrieval_source'], 'corpus.json')

    def test_kb_duplicate_satisfies_corpus_reservation_without_metadata_loss(self):
        self.data['knowledge_base.json'] = {'chunks': [
            {'pmid': '9', 'section': 'Results', 'pmcid': 'PMC9', 'text': 'HTT fresh'}]}
        self.data['corpus.json']['papers'] = {
            '9': {'title': 'HTT', 'abstract': 'HTT fresh', 'date': '2026 Oct'}}
        r = ct.search_papers('HTT', top_k=2)
        self.assertEqual(len(r['results']), 1)
        row = r['results'][0]
        self.assertEqual(row['source_url'], 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9/')
        self.assertAlmostEqual(row['rank_score'], 1 / 61)

    def test_single_result_keeps_rrf_local_priority(self):
        self.data['knowledge_base.json'] = {'chunks': [
            {'pmid': '1', 'section': 'Results', 'text': 'HTT assay'}]}
        self.data['corpus.json']['papers'] = {
            '9': {'title': 'HTT', 'abstract': 'HTT fresh', 'date': '2026 Oct'}}
        with patch.object(ct, '_upstash_search', return_value=[
            {'pmid': '2', 'text': 'Semantic passage'}]):
            self.assertEqual(ct.search_papers('HTT assay', top_k=1)['results'][0]['pmid'], '1')

    def test_corpus_remains_available_when_kb_load_fails(self):
        self.data['corpus.json']['papers'] = {
            '9': {'title': 'HTT', 'abstract': 'HTT fresh', 'date': '2026 Oct'}}
        def load(name):
            if name == 'knowledge_base.json':
                raise ValueError('broken KB')
            return self.data.get(name, {})
        with patch.object(ct, '_load', side_effect=load):
            r = ct.search_papers('HTT', top_k=2)
        self.assertEqual([p['pmid'] for p in r['results']], ['9'])
        self.assertEqual(r['results'][0]['retrieval_methods'], ['keyword'])

    def test_semantic_hit_has_date_and_unknown_index_freshness(self):
        import io
        import json
        self.data['corpus.json']['papers'] = {'9': {'date': '2026 Oct'}}
        payload = {'result': [{'metadata': {
            'pmid': '9', 'text': 'HTT finding', 'section': 'Results'}}]}
        # setUp replaces this function; use the saved implementation for this test.
        with patch.object(ct, '_upstash_search', side_effect=UPSTASH_SEARCH), \
                patch.object(ct, 'UPSTASH_URL', 'https://vector.test'), \
                patch.object(ct, 'UPSTASH_TOKEN', 'test'), \
                patch.object(ct.urllib.request, 'urlopen',
                             return_value=io.BytesIO(json.dumps(payload).encode())):
            row = ct.search_papers('HTT')['results'][0]
        self.assertEqual(row['publication_date'], '2026 Oct')
        self.assertEqual(row['date_precision'], 'month')
        self.assertEqual(row['retrieval_source'], 'semantic_index')
        self.assertEqual(row['index_updated_at'], 'unknown')

    def test_trial_rows_are_deduplicated_and_missing_date_is_not_global_date(self):
        self.data['data.json'] = {'last_updated': '2026-10-17', 'trials': [
            {'nct_id': 'NCT00000001', 'intervention': 'Testdrug'},
            {'nct_id': 'NCT00000001', 'intervention': 'Testdrug'},
            {'nct_id': 'invalid', 'intervention': 'Testdrug'}]}
        r = ct.check_drug_trials('Testdrug')
        self.assertEqual(r['matches'][0]['hd_trial_count'], 1)
        self.assertEqual(r['matches'][0]['evidence_as_of'], '')
        self.assertEqual(r['trial_source_status'], 'unknown')

    def test_semantic_failure_still_reserves_corpus_and_keeps_distinct_passages(self):
        self.data['knowledge_base.json'] = {'chunks': [
            {'pmid': '9', 'section': 'Results', 'text': 'HTT assay result'},
            {'pmid': '9', 'section': 'Methods', 'text': 'HTT assay method'}]}
        self.data['corpus.json']['papers'] = {
            '9': {'title': 'HTT', 'abstract': 'HTT abstract', 'date': '2026 Oct'}}
        with patch.object(ct, '_upstash_search', side_effect=OSError('offline')):
            r = ct.search_papers('HTT assay', top_k=2)
        self.assertEqual([row['text'] for row in r['results']],
                         ['HTT assay result', 'HTT abstract'])
        self.assertEqual(r['unavailable_retrievers'], ['semantic'])
        self.assertTrue(all(row['retrieval_methods'] == ['keyword'] for row in r['results']))

    def test_latest_date_ties_and_pmid_provenance_are_deterministic(self):
        self.data['corpus.json']['papers'] = {
            '001': {'date': '2026 Oct'}, '2': {'date': '2026 Oct'}}
        r = ct.get_latest_papers()
        self.assertEqual([row['pmid'] for row in r['papers']], ['2', '1'])
        self.assertEqual(r['papers'][1]['source_url'], 'https://pubmed.ncbi.nlm.nih.gov/1/')
        self.assertEqual(r['papers'][1]['publication_date'], '2026 Oct')

if __name__ == '__main__':unittest.main()


