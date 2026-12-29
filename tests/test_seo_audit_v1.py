import unittest
from scripts.seo_audit_v1 import audit
class SEO(unittest.TestCase):
    def test_missing(self):
        r=audit('<html></html>','https://example.com/','bad')
        self.assertEqual(r['checks']['canonical']['status'],'REVIEW')
        self.assertEqual(r['checks']['sitemap']['status'],'REVIEW')
        self.assertEqual(r['ai_rank'],'UNMEASURED')
    def test_valid(self):
        url='https://example.com/'
        h='<html lang="ko"><head><title>Test</title><link rel="canonical" href="'+url+'"><meta name="description" content="Test"><meta name="viewport" content="width=device-width"><script type="application/ld+json">{"@type":"Restaurant"}</script></head><body><h1>Test</h1><img alt="Food"><a href="tel:123">Call</a><a href="https://naver.me/test">Map</a></body></html>'
        r=audit(h,url,'<urlset><url><loc>'+url+'</loc></url></urlset>')
        self.assertEqual(r['review_count'],0)
        self.assertEqual(r['indexing'],'UNMEASURED')
