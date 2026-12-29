import pathlib, re, unittest, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
PAGES=['cheonggukjang','bulbaek','lunch','family','lunchbox','location']
BASE='https://chunson184-dot.github.io/yeokbuk-store-info/'
class LandingPages(unittest.TestCase):
    def test_pages_exist_and_seo(self):
        for slug in PAGES:
            html=(ROOT/f'{slug}.html').read_text(encoding='utf-8')
            self.assertIn(f'<link rel="canonical" href="{BASE}{slug}.html">',html)
            self.assertEqual(html.count('<h1>'),1,slug)
            self.assertIn('031-326-0018',html); self.assertIn('명지로 31',html)
            self.assertIn('https://naver.me/5YS2PoGa',html)
            self.assertIn('oo_analytics_consent_v2_G-TPTFL7XV24',html)
            self.assertIn('only-one-collector.only-one-yeokbuk.workers.dev/e',html)
            self.assertIn('href="./"',html)
            for other in PAGES:
                self.assertIn(f'href="{other}.html"',html)
    def test_index_links_and_sitemap(self):
        index=(ROOT/'index.html').read_text(encoding='utf-8')
        for slug in PAGES: self.assertIn(f'href="{slug}.html"',index)
        urls=[x.text for x in ET.fromstring((ROOT/'sitemap.xml').read_text()).iter() if x.tag.split('}')[-1]=='loc']
        self.assertEqual(urls,[BASE]+[f'{BASE}{s}.html' for s in PAGES])
    def test_no_new_consent_key(self):
        for slug in PAGES:
            html=(ROOT/f'{slug}.html').read_text(encoding='utf-8')
            keys=set(re.findall(r'oo_analytics_consent[0-9a-z_]*',html))
            self.assertTrue(all(k.startswith('oo_analytics_consent_v2_') for k in keys),keys)
if __name__=='__main__': unittest.main()
