#!/usr/bin/env python3
"""ONLY ONE stage 1: conservative, evidence-first search discovery audit.

No search ranking claims and no AI provider impersonation. Public robot simulation
checks host-root rules; never assumes a project subpath robots.txt is authoritative.
Runs offline or via ordinary GitHub Actions runner HTTPS. Python stdlib only.
"""
from __future__ import annotations
import argparse
import hashlib
from html.parser import HTMLParser
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET

CANONICAL = 'https://chunson184-dot.github.io/yeokbuk-store-info/'
ROOT = Path(__file__).resolve().parents[1]
USER_AGENTS = ('OAI-SearchBot', 'Googlebot', 'bingbot')
MAX_TEXT_BYTES = 1_500_000


class HeadParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ''
        self.meta = {}
        self.canonical = []
        self.scripts = []
        self.images = []
        self._title = False
        self._jsonld = False

    def handle_starttag(self, tag, attrs):
        attrs = {k: v or '' for k, v in attrs}
        if tag == 'title': self._title = True
        if tag == 'meta':
            key = (attrs.get('name') or attrs.get('http-equiv') or '').lower()
            if key: self.meta[key] = attrs.get('content', '')
        if tag == 'link' and 'canonical' in attrs.get('rel', '').lower().split():
            self.canonical.append(attrs.get('href', ''))
        if tag == 'script' and attrs.get('type', '').lower() == 'application/ld+json':
            self._jsonld = True
            self.scripts.append('')
        if tag == 'img': self.images.append(attrs.get('src', ''))

    def handle_endtag(self, tag):
        if tag == 'title': self._title = False
        if tag == 'script': self._jsonld = False

    def handle_data(self, data):
        if self._title: self.title += data
        if self._jsonld: self.scripts[-1] += data


def parse_page(html_text):
    parser = HeadParser()
    parser.feed(html_text)
    return parser


def menu_items(schema):
    node = schema.get('hasMenu', {})
    if isinstance(node, list): nodes = node
    else: nodes = [node]
    items = []
    def walk(obj):
        if isinstance(obj, list):
            for x in obj: walk(x)
        if isinstance(obj, dict):
            if obj.get('@type') == 'MenuItem': items.append(obj)
            for v in obj.values(): walk(v)
    walk(nodes)
    return items


def inspect_markup(content, data, canonical=CANONICAL, owner_dish_images=None):
    warnings = []
    page = parse_page(content)
    if not page.title or data['store_name'] not in page.title:
        warnings.append('TITLE_STORE_NAME_MISSING')
    if page.canonical != [canonical]: warnings.append('CANONICAL_MISMATCH')
    for name in ('robots', 'googlebot', 'bingbot'):
        if re.search(r'\b(noindex|none)\b', page.meta.get(name, ''), flags=re.I):
            warnings.append('NOINDEX_META_'+name.upper())
    if data['store_name'] not in content or data['address'] not in content or data['telephone'] not in content:
        warnings.append('STORE_IDENTITY_MISSING_IN_HTML')
    try:
        schemas = [json.loads(x) for x in page.scripts]
        restaurant = next(x for x in schemas if x.get('@type') == 'Restaurant')
        if restaurant.get('name') != data['store_name'] or restaurant.get('url') != canonical:
            warnings.append('SCHEMA_IDENTITY_MISMATCH')
        if restaurant.get('address', {}).get('streetAddress', '') not in data['address']:
            warnings.append('SCHEMA_ADDRESS_MISMATCH')
        items = menu_items(restaurant)
        got = {(x.get('name'), int(x.get('offers', {}).get('price', -1))) for x in items}
        expected = {(x['name'], x['price_krw']) for x in data['menu']}
        if got != expected or len(items) != len(expected): warnings.append('SCHEMA_MENU_MISMATCH')
    except (ValueError, KeyError, StopIteration, TypeError):
        warnings.append('RESTAURANT_SCHEMA_INVALID')
    for item in data['photo_slots']:
        path = 'assets/images/'+item['filename']
        if item['filename'] in ('menu_food.webp', 'menu_lunchbox.webp'):
            if path in page.images: warnings.append('ARCHIVED_MENU_BOARD_STILL_VISIBLE_'+item['filename'])
        elif path not in page.images:
            warnings.append('IMAGE_REFERENCE_MISSING_'+item['filename'])
    for path in owner_dish_images or []:
        if path not in page.images: warnings.append('OWNER_MENU_IMAGE_REFERENCE_MISSING_'+path)
    return {'status': 'PASS' if not warnings else 'FAIL', 'checks': warnings, 'title': page.title,
            'canonical': page.canonical, 'schema_menu_count': len(data.get('menu', [])),
            'image_count': len(page.images)}


def audit_local(repo=ROOT):
    try:
        page = (repo/'index.html').read_text(encoding='utf-8')
        facts = json.loads((repo/'data/store_information.json').read_text(encoding='utf-8'))
        owner_manifest = repo/'data/owner_menu_photos_v7.json'
        owner_rows = json.loads(owner_manifest.read_text(encoding='utf-8'))['items'] if owner_manifest.is_file() else []
        result = inspect_markup(page, facts, owner_dish_images=[r['public_path'] for r in owner_rows])
        errors = result['checks'][:]
        if len(facts['photo_slots']) != 5 or len(facts['menu']) != 12:
            errors.append('UNEXPECTED_APPROVED_MENU_PHOTO_COUNT')
        for item in facts['photo_slots']:
            p = repo/'assets/images'/item['filename']
            if not p.is_file(): errors.append('MISSING_ORIGINAL_'+item['filename']);continue
            blob = p.read_bytes()
            if len(blob) != item['bytes'] or hashlib.sha256(blob).hexdigest() != item['sha256']:
                errors.append('ALTERED_ORIGINAL_'+item['filename'])
        if owner_manifest.is_file():
            if len(owner_rows) != 6: errors.append('OWNER_DISH_PHOTO_COUNT_NOT_SIX')
            for item in owner_rows:
                path = repo/item['public_path']
                if not path.is_file():
                    errors.append('MISSING_OWNER_DISH_'+item['public_path'])
                    continue
                blob = path.read_bytes()
                if (len(blob) != item['bytes']
                    or hashlib.sha256(blob).hexdigest() != item['sha256']):
                    errors.append('ALTERED_OWNER_DISH_'+item['public_path'])
        sitemap = ET.fromstring((repo/'sitemap.xml').read_text(encoding='utf-8'))
        urls = [n.text for n in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        landing = [CANONICAL + slug + '.html' for slug in ('cheonggukjang','bulbaek','lunch','family','lunchbox','location')]
        if urls != [CANONICAL] + landing: errors.append('SITEMAP_URL_MISMATCH')
        key_files = [p for p in repo.glob('*.txt') if re.fullmatch('[A-Za-z0-9-]{8,128}',p.stem)]
        if len(key_files)!=1 or key_files[0].read_text(encoding='utf-8').strip()!=key_files[0].stem:
            errors.append('INDEXNOW_PROOF_INVALID')
        result.update({'status':'PASS' if not errors else 'FAIL', 'checks':errors,
                       'indexnow_filename': key_files[0].name if len(key_files)==1 else None,
                       'note':'Project-subfolder robots.txt is NOT the host-root robots policy'})
        return result
    except (OSError,ValueError,KeyError,ET.ParseError) as exc:
        return {'status':'FAIL','checks':['LOCAL_VALIDATION_EXCEPTION_'+type(exc).__name__]}


def fetch(url, user_agent='ONLY-ONE-Discoverability-Audit/1.0', max_bytes=MAX_TEXT_BYTES):
    """One bounded HTTPS GET; redirects outside the original hostname are rejected."""
    if urlsplit(url).scheme != 'https': raise ValueError('HTTPS_REQUIRED')
    req = Request(url, headers={'User-Agent':user_agent, 'Accept':'*/*'})
    try:
        with urlopen(req, timeout=15) as resp:
            effective = resp.geturl()
            if urlsplit(effective).hostname != urlsplit(url).hostname:
                raise ValueError('REDIRECT_CROSS_HOST')
            body = resp.read(max_bytes+1)
            if len(body)>max_bytes: raise ValueError('RESPONSE_TOO_LARGE')
            return {'code':resp.status,'body':body,'headers':dict(resp.headers), 'effective_url':effective}
    except HTTPError as err:
        body = err.read(2048)
        return {'code':err.code,'body':body,'headers':dict(err.headers),'effective_url':url}


def root_robot_evaluation(root_response, url=CANONICAL):
    status = root_response['code']
    if status in (404, 410):
        return {'status':'PASS', 'reason':'HOST_ROOT_ROBOTS_ABSENT_NO_RESTRICTION',
                'rules_checked_at':'HOST_ROOT', 'per_bot':{a:'ALLOW_BY_DEFAULT' for a in USER_AGENTS}}
    if status == 429 or status >= 500:
        return {'status':'HOLD','reason':'HOST_ROOT_ROBOTS_TEMPORARILY_UNAVAILABLE','http_code':status}
    if status != 200:
        return {'status':'HOLD','reason':'HOST_ROOT_ROBOTS_HTTP_UNEXPECTED','http_code':status}
    text = root_response['body'].decode('utf-8','replace')
    parser = RobotFileParser()
    parser.parse(text.splitlines())
    per_bot = {a:'ALLOW' if parser.can_fetch(a,url) else 'BLOCK' for a in USER_AGENTS}
    return {'status':'FAIL' if 'BLOCK' in per_bot.values() else 'PASS',
            'reason':'HOST_ROOT_RULES_EVALUATED','per_bot':per_bot,'http_code':status}


def audit_live(repo=ROOT):
    results = {}
    def stage(name, url, max_bytes=MAX_TEXT_BYTES):
        try:
            reply = fetch(url, max_bytes=max_bytes)
            results[name]={'http': reply['code'],'final_url':reply['effective_url']}
            return reply
        except (URLError, OSError, ValueError, TimeoutError) as exc:
            results[name]={'status':'HOLD','reason':'NETWORK_OR_REDIRECT_'+type(exc).__name__}
            return None
    owner_manifest=repo/'data/owner_menu_photos_v7.json'
    owner_rows=json.loads(owner_manifest.read_text(encoding='utf8'))['items'] if owner_manifest.is_file() else []
    page = stage('public_page',CANONICAL)
    if page:
        content_type=next((v for k,v in page['headers'].items() if k.lower()=='content-type'),'')
        header_robots=next((v for k,v in page['headers'].items() if k.lower()=='x-robots-tag'),'')
        result=inspect_markup(
            page['body'].decode('utf8','replace'),
            json.loads((repo/'data/store_information.json').read_text(encoding='utf8')),
            owner_dish_images=[r['public_path'] for r in owner_rows])
        results['public_page'].update({'status':'PASS' if page['code']==200 and 'text/html' in content_type and result['status']=='PASS' and not re.search(r'\b(noindex|none)\b',header_robots,re.I) else 'FAIL', 'markup':result,'x_robots_noindex':bool(re.search(r'\b(noindex|none)\b',header_robots,re.I))})
    origin=urlsplit(CANONICAL)
    robots_url=f'{origin.scheme}://{origin.netloc}/robots.txt'
    robots=stage('host_root_robots',robots_url,max_bytes=150_000)
    if robots:
        results['host_root_robots']=root_robot_evaluation(robots)
        results['host_root_robots']['url']=robots_url
    sitemap=stage('sitemap',CANONICAL+'sitemap.xml',max_bytes=120_000)
    if sitemap:
        try:
            tree=ET.fromstring(sitemap['body'])
            urls=[e.text for e in tree.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        except ET.ParseError:
            urls=[]
        results['sitemap'].update({'status':'PASS' if sitemap['code']==200 and urls==[CANONICAL] + [CANONICAL + slug + '.html' for slug in ('cheonggukjang','bulbaek','lunch','family','lunchbox','location')] else 'FAIL','canonical_in_sitemap':CANONICAL in urls})
    facts=json.loads((repo/'data/store_information.json').read_text(encoding='utf8'))
    results['images']={'status':'PASS','checked':[]}
    photo_checks=list(facts['photo_slots'])
    for row in owner_rows:
        photo_checks.append({'filename':row['public_path'].removeprefix('assets/images/'),
                             'bytes':row['bytes'], 'sha256':row['sha256']})
    for item in photo_checks:
        url=CANONICAL+'assets/images/'+item['filename']
        photo=stage('_image_tmp',url,max_bytes=max(500_000,item['bytes']+1))
        detail=results.pop('_image_tmp',{})
        sha=hashlib.sha256(photo['body']).hexdigest() if photo and photo['code']==200 else None
        valid=bool(photo and photo['code']==200 and sha==item['sha256'] and len(photo['body'])==item['bytes'])
        results['images']['checked'].append({'name':item['filename'],'bytes_preserved':valid,'expected_bytes':item['bytes'],'actual_bytes':len(photo['body']) if photo else None,'actual_sha256':sha,**detail})
        if not valid:
            if photo: results['images']['status']='FAIL'
            elif results['images']['status']!='FAIL': results['images']['status']='HOLD'
    key_files=[p for p in repo.glob('*.txt') if re.fullmatch('[A-Za-z0-9-]{8,128}',p.stem)]
    if len(key_files)==1:
        keyurl=CANONICAL+key_files[0].name
        key_result=stage('indexnow_key',keyurl,2000)
        if key_result:
            results['indexnow_key'].update({'status':'PASS' if key_result['code']==200 and key_result['body'].decode('utf8','replace').strip()==key_files[0].stem else 'FAIL'})
    else:
        results['indexnow_key']={'status':'FAIL','reason':'NO_UNIQUE_KEY'}
    codes=[r.get('status') for r in results.values()]
    status='FAIL' if 'FAIL' in codes else ('HOLD' if 'HOLD' in codes or len(results)<5 else 'PASS')
    return {'status':status,'checks':results,'note':'Robot rules are simulated from the host ROOT. No proof of actual provider fetch/indexing.'}


def write_report(report,path):
    target=Path(path)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'verdict':report['verdict'],'local':report['offline']['status'],
                      'live':report['online']['status'] if report['online'] else 'NOT_RUN',
                      'report':str(target)},ensure_ascii=False))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--mode',choices=['offline','live'],default='offline')
    ap.add_argument('--report',default='discovery-audit.json')
    args=ap.parse_args()
    local=audit_local()
    online=audit_live() if args.mode=='live' and local['status']=='PASS' else None
    verdict= 'FAIL' if local['status']=='FAIL' or (online and online['status']=='FAIL') else 'HOLD' if not online or online['status']!='PASS' else 'PASS_DISCOVERY_READY_NOT_INDEXED'
    report={'schema_version':'1.0','created_at_utc':datetime.now(timezone.utc).isoformat(),
            'page':CANONICAL,'offline':local,'online':online,'verdict':verdict,
            'indexing_verified':'UNKNOWN','oai_searchbot_actual_visit':'UNKNOWN',
            'ai_recommendation_rank':'UNKNOWN','owner_account_submission':'NOT_VERIFIED',
            'scope':'TECHNICAL_DISCOVERABILITY_ONLY'}
    write_report(report,args.report)
    if verdict=='FAIL': return 2
    if verdict=='HOLD': return 3
    return 0


if __name__=='__main__':
    raise SystemExit(main())
