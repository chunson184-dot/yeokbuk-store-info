import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('discovery_gate',HERE/'scripts/discovery_gate.py')
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)


class DiscoveryContractTests(unittest.TestCase):
    def setUp(self):
        self.data={'store_name':'할머니의 부뚜막 역북점','address':'경기도 용인시 처인구 명지로 31, 103호', 'telephone':'031-326-0018','menu':[{'name':'청국장 백반','price_krw':10000}], 'photo_slots':[{'filename':'storefront.webp'}]}
        self.html='''<html><head><title>할머니의 부뚜막 역북점</title><meta name="robots" content="index,follow"><link rel="canonical" href="%s"><script type="application/ld+json">%s</script></head><body>%s %s %s<img src="assets/images/storefront.webp"></body></html>'''
        self.schema={'@type':'Restaurant','name':self.data['store_name'],'url':gate.CANONICAL,'address':{'streetAddress':'명지로 31, 103호'},'hasMenu':{'hasMenuSection':{'hasMenuItem':[{'@type':'MenuItem','name':'청국장 백반','offers':{'price':10000}}]}}}

    def sample(self):
        return self.html%(gate.CANONICAL,json.dumps(self.schema,ensure_ascii=False),self.data['store_name'],self.data['address'],self.data['telephone'])

    def test_good_markup(self):
        self.assertEqual(gate.inspect_markup(self.sample(),self.data)['status'],'PASS')

    def test_broken_canonical_rejected(self):
        self.assertIn('CANONICAL_MISMATCH',gate.inspect_markup(self.sample().replace('href="'+gate.CANONICAL,'href="https://example.invalid/'),self.data)['checks'])

    def test_noindex_rejected(self):
        self.assertTrue(any(x.startswith('NOINDEX_META') for x in gate.inspect_markup(self.sample().replace('index,follow','noindex,follow'),self.data)['checks']))

    def test_wrong_menu_price_rejected(self):
        self.assertIn('SCHEMA_MENU_MISMATCH',gate.inspect_markup(self.sample().replace('10000','10001'),self.data)['checks'])

    def test_absent_root_robots_allows_by_default(self):
        response={'code':404,'body':b'','headers':{}}
        self.assertEqual(gate.root_robot_evaluation(response)['status'],'PASS')

    def test_blocked_openai_bot_fails(self):
        response={'code':200,'body':b'User-agent: OAI-SearchBot\nDisallow: /\n\nUser-agent: *\nAllow: /','headers':{}}
        result=gate.root_robot_evaluation(response)
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(result['per_bot']['OAI-SearchBot'],'BLOCK')

    def test_root_server_error_is_hold(self):
        self.assertEqual(gate.root_robot_evaluation({'code':503})['status'],'HOLD')

    def test_project_subpath_robots_not_root(self):
        # Critically: only /robots.txt at host root is authoritative.
        origin=gate.CANONICAL.split('/')[0]+'//'+gate.CANONICAL.split('/')[2]
        self.assertEqual(origin+'/robots.txt','https://chunson184-dot.github.io/robots.txt')
        self.assertNotEqual(origin+'/robots.txt',gate.CANONICAL+'robots.txt')

    def test_live_audit_can_pass_without_claiming_indexing(self):
        from unittest.mock import patch
        import hashlib
        from xml.etree import ElementTree as ET
        from urllib.parse import urlsplit
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp)
            (repo/'data').mkdir()
            photo=b'RIFF' + b'1234WEBP' + b'test'
            data={**self.data, 'photo_slots':[{'filename':'storefront.webp',
                  'sha256':hashlib.sha256(photo).hexdigest(), 'bytes':len(photo)}]}
            (repo/'data/store_information.json').write_text(json.dumps(data,ensure_ascii=False))
            key='abcd123456789012'
            (repo/(key+'.txt')).write_text(key)
            urls=[gate.CANONICAL]+[gate.CANONICAL+s+'.html' for s in ('cheonggukjang','bulbaek','lunch','family','lunchbox','location')]
            def sitemap_xml(items):
                return '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in items)+'</urlset>'
            sitemap=sitemap_xml(urls)
            def response(url, **kw):
                if url==gate.CANONICAL: body=self.sample().encode('utf8');mime='text/html'
                elif url.endswith('/robots.txt'):return {'code':404,'body':b'', 'headers':{}, 'effective_url':url}
                elif url.endswith('/sitemap.xml'):body=sitemap.encode('utf8');mime='application/xml'
                elif url.endswith('/storefront.webp'):body=photo;mime='image/webp'
                elif url.endswith('/'+key+'.txt'):body=key.encode();mime='text/plain'
                else:raise AssertionError(url)
                return {'code':200,'body':body,'headers':{'Content-Type':mime},'effective_url':url}
            with patch.object(gate,'fetch',side_effect=response):
                result=gate.audit_live(repo)
            self.assertEqual(result['status'],'PASS',result)
            self.assertEqual(result['checks']['host_root_robots']['status'],'PASS')
            self.assertEqual(result['checks']['images']['status'],'PASS')
            for invalid in (urls[:1], urls[:-1], urls+[urls[-1]], urls[:-1]+['https://example.invalid/']):
                sitemap=sitemap_xml(invalid)
                with self.subTest(urls=invalid), patch.object(gate,'fetch',side_effect=response):
                    self.assertEqual(gate.audit_live(repo)['checks']['sitemap']['status'],'FAIL')

    def test_local_current_repo_source_integrity_when_present(self):
        if (HERE/'data/store_information.json').exists():
            result=gate.audit_local(HERE)
            self.assertEqual(result['status'],'PASS',result['checks'])


class IndexNowTests(unittest.TestCase):
    def test_key_location_scope(self):
        spec2=importlib.util.spec_from_file_location('indexnow_notify',HERE/'scripts/indexnow_notify.py')
        import sys
        sys.modules['discovery_gate']=gate
        module=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(module)
        key='abcdef1234567890'
        url=module.indexnow_url(key,gate.CANONICAL+key+'.txt')
        self.assertIn('keyLocation=',url)
        with self.assertRaises(ValueError):module.indexnow_url(key,'https://elsewhere.example/'+key+'.txt')


if __name__=='__main__':unittest.main()
