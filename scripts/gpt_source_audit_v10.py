import argparse
import json
from urllib.parse import urlsplit
from pathlib import Path

QUESTION = "역북동 맛집 추천해줘"
OFFICIAL = "https://chunson184-dot.github.io/yeokbuk-store-info/"

def official(url):
    a, b = urlsplit(url), urlsplit(OFFICIAL)
    return a.scheme == 'https' and a.netloc == b.netloc and (a.path.rstrip('/') == b.path.rstrip('/') or a.path.startswith(b.path))

def audit(record):
    if record.get('question') != QUESTION:
        raise ValueError('Exact primary question required')
    if record.get('provider') != 'ChatGPT':
        raise ValueError('ChatGPT evidence required')
    if not record.get('evidence_ref') or not record.get('captured_at'):
        raise ValueError('Evidence reference and capture time required')
    sources = record.get('sources')
    if not isinstance(sources, list) or any(not isinstance(x,str) or urlsplit(x).scheme not in ('http','https') or not urlsplit(x).hostname for x in sources):
        raise ValueError('Observed source URLs required')
    answer = record.get('answer_links')
    card = record.get('card_website')
    if answer is not None and (not isinstance(answer,list) or any(not isinstance(x,str) for x in answer)):
        raise ValueError('answer_links must be list or null')
    if card is not None and not isinstance(card,str):
        raise ValueError('card_website must be string or null')
    photo = record.get('photo_status','UNKNOWN')
    if photo not in ('MATCH','MISMATCH','UNKNOWN'):
        raise ValueError('Invalid photo status')
    return {'question':QUESTION,'evidence_ref':record['evidence_ref'],'captured_at':record['captured_at'],
            'source_domains':sorted({urlsplit(x).hostname for x in sources}),
            'official_source_observed':any(official(x) for x in sources),
            'direct_answer_link':'UNKNOWN' if answer is None else 'PASS' if any(official(x) for x in answer) else 'NOT_OBSERVED',
            'card_website':'UNKNOWN' if card is None else 'PASS' if official(card) else 'NOT_OBSERVED',
            'photo_status':photo,'personalization':record.get('personalization','UNKNOWN'),
            'scope':'OBSERVED_EVIDENCE_ONLY'}

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('evidence',type=Path)
    args=p.parse_args()
    print(json.dumps(audit(json.loads(args.evidence.read_text(encoding='utf8'))),ensure_ascii=False,indent=2))
