import unittest
import json
from pathlib import Path
from scripts.gpt_source_audit_v10 import audit, QUESTION, OFFICIAL
from scripts.discovery_gate import parse_page

ROOT = Path(__file__).resolve().parents[1]

class DirectLinkTests(unittest.TestCase):
    def record(self, **changes):
        r = dict(question=QUESTION, provider='ChatGPT', evidence_ref='SYNTHETIC_TEST_ONLY',
                 captured_at='2026-12-17T00:00:00Z', sources=[], answer_links=[],
                 card_website=None)
        r.update(changes)
        return r

    def test_official_page_identity(self):
        page = parse_page((ROOT/'index.html').read_text(encoding='utf8'))
        restaurant = next(json.loads(s) for s in page.scripts if json.loads(s).get('@type')=='Restaurant')
        self.assertEqual(page.canonical, [OFFICIAL])
        self.assertEqual(restaurant['url'], OFFICIAL)
        self.assertEqual(restaurant['mainEntityOfPage']['url'], OFFICIAL)
        self.assertEqual(restaurant['hasMenu']['url'], OFFICIAL+'#menu')

    def test_citation_is_not_direct_link(self):
        r = audit(self.record(sources=[OFFICIAL]))
        self.assertTrue(r['official_source_observed'])
        self.assertEqual(r['direct_answer_link'], 'NOT_OBSERVED')

    def test_map_link_is_not_official_link(self):
        r = audit(self.record(answer_links=['https://maps.google.com/'], card_website='https://maps.google.com/'))
        self.assertEqual(r['direct_answer_link'], 'NOT_OBSERVED')
        self.assertEqual(r['card_website'], 'NOT_OBSERVED')

    def test_direct_answer_is_separate_from_card(self):
        r = audit(self.record(answer_links=[OFFICIAL]))
        self.assertEqual(r['direct_answer_link'], 'PASS')
        self.assertEqual(r['card_website'], 'UNKNOWN')

    def test_missing_evidence_not_success(self):
        r = audit(self.record(answer_links=None))
        self.assertEqual(r['direct_answer_link'], 'UNKNOWN')

    def test_wrong_question_rejected(self):
        with self.assertRaises(ValueError):
            audit(self.record(question='역북동 한식 맛집 추천'))

if __name__ == '__main__':
    unittest.main()
