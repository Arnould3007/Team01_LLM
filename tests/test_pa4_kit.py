"""Unit tests for the PA4 kit. Synthetic test inputs only: they check the scoring logic, not any model."""
import json, tempfile, unittest
from pathlib import Path
from src import pa4_eval as E
from src.pricing import cost_usd
from src.pa4_cache_test import main as cache_main

ROOT = Path(__file__).resolve().parents[1]


class Scoring(unittest.TestCase):
    def test_strip_citations(self):
        self.assertEqual(E.strip_citations('EUR 120,000 [CTR-001::FEES].'), 'EUR 120,000')
        self.assertEqual(E.strip_citations('Yes [CTR-002::TERM, CTR-002::FEES]'), 'Yes')

    def test_em_and_numbers(self):
        self.assertEqual(E.exact_match('EUR 120,000', 'EUR 120,000'), 1)
        self.assertEqual(E.exact_match('99.95%', '99.95 %'), 1)
        self.assertEqual(E.key_fact_check('The target is 99.9%', '99.90%'), 1)   # numeric value, not string
        self.assertEqual(E.key_fact_check('The target is 99.5%', '99.95%'), 0)

    def test_polarity(self):
        self.assertEqual(E.key_fact_check('Yes, it renews automatically', 'Yes'), 1)
        self.assertEqual(E.key_fact_check('No, there is no cap', 'No'), 1)
        self.assertEqual(E.key_fact_check('Yes', 'No'), 0)
        # iteration D: polarity is found anywhere in the answer (Q06-style phrasing)
        self.assertEqual(E.key_fact_check('Based on the provided context, there is no contractual cap on variable charges.', 'No'), 1)

    def test_f1(self):
        self.assertAlmostEqual(E.token_f1('30 days notice', '30 days'), 0.8)

    def test_p95(self):
        self.assertEqual(E.p95(list(range(1, 21))), 19)

    def test_cost(self):
        self.assertAlmostEqual(cost_usd('gemini-2.5-flash', 1_000_000, 0), 0.30)
        self.assertIsNone(cost_usd('unknown-model', 10, 10))
        self.assertIsNone(cost_usd('gemini-3.5-flash-lite', 10, 10))  # no published price -> not estimated


class Pipeline(unittest.TestCase):
    def _answers(self, mutate=None):
        golden = E.load_golden(ROOT / 'data')
        rows = []
        for g in golden:
            r = {'question_id': g['question_id'], 'question': g['question'], 'expected_source_id': g['expected_source_id'],
                 'retrieved_ids': [g['expected_source_id'], 'CTR-001::TERM', 'CTR-002::TERM'], 'mode': 'live',
                 'answer': f"{g['expected_short_answer']} [{g['expected_source_id']}]", 'latency_ms': 100, 'input_tokens': 200,
                 'output_tokens': 20, 'model': 'gemini-2.5-flash'}
            rows.append(r)
        if mutate:
            mutate(rows)
        d = tempfile.mkdtemp(); p = Path(d) / 'a.jsonl'
        p.write_text('\n'.join(json.dumps(r) for r in rows))
        return p, d

    def test_perfect_synthetic(self):
        p, d = self._answers()
        s = E.main(['--answers', str(p), '--out', d, '--label', 't'])
        self.assertEqual(s['auto_correct_and_grounded'], 25); self.assertEqual(s['critical_citation_failures'], 0)

    def test_fabricated_citation_is_critical(self):
        def m(rows): rows[0]['answer'] = 'EUR 120,000 [CTR-005::FEES]'
        p, d = self._answers(m)
        s = E.main(['--answers', str(p), '--out', d, '--label', 't'])
        self.assertEqual(s['critical_citation_failures'], 1); self.assertEqual(s['auto_correct_and_grounded'], 24)

    def test_missing_id_refused(self):
        p, d = self._answers(lambda rows: rows.pop())
        with self.assertRaises(SystemExit):
            E.main(['--answers', str(p), '--out', d, '--label', 't'])

    def test_offline_is_not_run(self):
        def m(rows):
            for r in rows: r['answer'] = None
        p, d = self._answers(m)
        s = E.main(['--answers', str(p), '--out', d, '--label', 't'])
        self.assertEqual(s['n_generated'], 0); self.assertNotIn('exact_match', s)


class Cache(unittest.TestCase):
    def test_invalidation(self):
        self.assertTrue(cache_main())


if __name__ == '__main__':
    unittest.main()
