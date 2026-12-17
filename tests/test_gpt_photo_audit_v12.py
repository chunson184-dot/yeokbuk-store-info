import unittest
from scripts.gpt_photo_audit_v12 import catalog, compare, ROOT

class PhotoAuditTests(unittest.TestCase):
    def test_originals(self):
        rows=catalog()
        self.assertEqual(len(rows),11)
        self.assertEqual(sum(r['archived'] for r in rows),2)
        for r in rows:
            result=compare((ROOT/r['path']).read_bytes(),rows)
            self.assertEqual(result['status'],'ARCHIVED_MENU_MATCH' if r['archived'] else 'APPROVED_ORIGINAL_MATCH')
    def test_unknown(self):
        self.assertEqual(compare(b'not an original photo',catalog())['status'],'UNKNOWN_REENCODED_OR_OTHER')
