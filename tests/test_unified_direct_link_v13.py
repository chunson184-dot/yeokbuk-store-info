import unittest
from scripts.unified_direct_link_v13 import evaluate, PROVIDERS, QUESTION, OFFICIAL

class UnifiedTests(unittest.TestCase):
    def test_unmeasured(self):
        self.assertFalse(evaluate([])['all_verified'])
    def test_all(self):
        rows=[dict(provider=p,question=QUESTION,evidence_ref='SYNTHETIC',captured_at='2026-12-18T00:00:00Z',sources=[OFFICIAL],answer_links=[OFFICIAL],click_verified=True,personalization='OFF') for p in PROVIDERS]
        self.assertTrue(evaluate(rows)['all_verified'])
        rows[1]['answer_links']=['https://maps.google.com/']
        self.assertFalse(evaluate(rows)['all_verified'])
        rows[1]['answer_links']=[OFFICIAL]
        rows[1]['click_verified']=False
        self.assertFalse(evaluate(rows)['all_verified'])
