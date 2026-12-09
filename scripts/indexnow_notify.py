#!/usr/bin/env python3
"""Owner-controlled IndexNow notification. Only run after verified successful deploy.
A 200/202 means URL received, NOT indexed or ranked. No repeated scheduled pings.
"""
import argparse
import json
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
try:
    from discovery_gate import CANONICAL,ROOT
except ImportError:
    from scripts.discovery_gate import CANONICAL,ROOT


def indexnow_url(key, key_location):
    # Use same-host project subfolder keyLocation; key is restricted to this directory.
    from urllib.parse import urlsplit
    if urlsplit(key_location).hostname != urlsplit(CANONICAL).hostname:
        raise ValueError('CROSS_HOST_KEY_LOCATION')
    if not key_location.startswith(CANONICAL) or not key_location.endswith('/'+key+'.txt'):
        raise ValueError('KEY_LOCATION_OUT_OF_SCOPE')
    return 'https://www.bing.com/indexnow?'+urlencode({'url':CANONICAL,'key':key,'keyLocation':key_location})


def submit(report_path, output_path):
    state=json.loads(Path(report_path).read_text(encoding='utf8'))
    out={'created_at_utc':datetime.now(timezone.utc).isoformat(), 'target':CANONICAL,
         'indexing_verified':'UNKNOWN','ai_recommendation_rank':'UNKNOWN'}
    if state.get('verdict')!='PASS_DISCOVERY_READY_NOT_INDEXED':
        out.update(status='NOT_SUBMITTED',reason='DISCOVERY_GATE_NOT_PASS')
    else:
        keys=[p for p in ROOT.glob('*.txt') if p.stem.isalnum() and 8 <= len(p.stem) <=128]
        if len(keys)!=1:
            out.update(status='NOT_SUBMITTED',reason='INDEXNOW_KEY_NOT_UNIQUE')
        else:
            key=keys[0].stem
            url=indexnow_url(key,CANONICAL+keys[0].name)
            try:
                with urlopen(Request(url,headers={'User-Agent':'ONLY-ONE-Owner-IndexNow/1.0'}),timeout=20) as response:
                    code=response.status
            except HTTPError as exc: code=exc.code
            except (URLError,OSError,TimeoutError) as exc:
                code=None
                out.update(status='NETWORK_UNVERIFIED',error_type=type(exc).__name__)
            if code is not None:
                out.update(http_status=code,status='URL_RECEIVED_NOT_INDEXED' if code in (200,202) else 'SUBMISSION_REJECTED')
    Path(output_path).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(out,ensure_ascii=False))
    return 0 if out['status']=='URL_RECEIVED_NOT_INDEXED' else 2


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--report',default='discovery-audit.json');ap.add_argument('--out',default='indexnow-result.json')
    args=ap.parse_args();raise SystemExit(submit(args.report,args.out))
