"""Offline SEO evidence audit. No ranking or indexing claims."""
from html.parser import HTMLParser
from pathlib import Path
import json, re, sys
from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.title=''; self.in_title=False; self.meta={}; self.links=[]; self.images=[]; self.h1=0; self.canonical=[]; self.lang=''; self.ld=[]; self.in_ld=False; self.body=''
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='html': self.lang=a.get('lang','')
        if tag=='title': self.in_title=True
        if tag=='h1': self.h1+=1
        if tag=='meta': self.meta[a.get('name','').lower()]=a.get('content','')
        if tag=='link' and a.get('rel')=='canonical': self.canonical.append(a.get('href',''))
        if tag=='a': self.links.append(a.get('href',''))
        if tag=='img': self.images.append(a)
        if tag=='script' and a.get('type')=='application/ld+json': self.in_ld=True
    def handle_endtag(self, tag):
        if tag=='title': self.in_title=False
        if tag=='script': self.in_ld=False
    def handle_data(self, data):
        if self.in_title: self.title+=data
        if self.in_ld: self.ld.append(data)
        self.body+=data+' '

def audit(html, url, sitemap):
    p=Page(); p.feed(html)
    checks={}
    def check(name, ok, evidence): checks[name]={'status':'PASS' if ok else 'REVIEW','evidence':evidence}
    check('title',bool(p.title.strip()),p.title)
    check('description',bool(p.meta.get('description')),p.meta.get('description',''))
    check('canonical',p.canonical==[url],p.canonical)
    check('viewport',bool(p.meta.get('viewport')),p.meta.get('viewport',''))
    check('language',bool(p.lang),p.lang)
    check('heading',p.h1==1,p.h1)
    check('robots_meta','noindex' not in p.meta.get('robots','').lower(),p.meta.get('robots',''))
    check('image_alt',all(x.get('alt','').strip() for x in p.images),{'images':len(p.images),'missing':sum(not x.get('alt','').strip() for x in p.images)})
    check('phone_link',any(x.startswith('tel:') for x in p.links),sum(x.startswith('tel:') for x in p.links))
    check('naver_link',any(urlparse(x).hostname in ('naver.me','place.naver.com','m.place.naver.com','map.naver.com') for x in p.links),[x for x in p.links if urlparse(x).hostname in ('naver.me','place.naver.com','m.place.naver.com','map.naver.com')])
    try:
        nodes=[json.loads(x) for x in p.ld]; check('structured_data',bool(nodes),len(nodes))
    except ValueError: check('structured_data',False,'invalid JSON')
    try:
        urls=[x.text for x in ET.fromstring(sitemap).iter() if x.tag.split('}')[-1]=='loc']; check('sitemap',url in urls,urls)
    except ET.ParseError: check('sitemap',False,'invalid XML')
    return {'url':url,'checks':checks,'review_count':sum(x['status']=='REVIEW' for x in checks.values()),'indexing':'UNMEASURED','ai_rank':'UNMEASURED','traffic':'UNMEASURED'}

if __name__=='__main__':
    root=Path(sys.argv[1]); print(json.dumps(audit((root/'index.html').read_text(),sys.argv[2],(root/'sitemap.xml').read_text()),ensure_ascii=False,indent=2))
