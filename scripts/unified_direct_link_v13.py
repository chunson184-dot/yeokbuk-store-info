import json
import argparse
from pathlib import Path
from scripts.gpt_source_audit_v10 import audit, QUESTION, OFFICIAL

PROVIDERS = ('ChatGPT','Claude','Gemini')

def evaluate(records):
    results = {}
    for record in records:
        provider = record.get('provider')
        if provider not in PROVIDERS or provider in results:
            raise ValueError('One record per supported provider required')
        result = audit(dict(record, provider='ChatGPT'))
        result['provider'] = provider
        result['click_verified'] = record.get('click_verified') is True
        result['verified_direct_link'] = (
            result['direct_answer_link'] == 'PASS'
            and result['click_verified']
            and result['personalization'] == 'OFF'
        )
        results[provider] = result
    return {'question':QUESTION,'official_url':OFFICIAL,
            'providers':{p:results.get(p,{'status':'UNMEASURED'}) for p in PROVIDERS},
            'all_verified':all(results.get(p,{}).get('verified_direct_link',False) for p in PROVIDERS)}

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('evidence',type=Path,nargs='?')
    args=parser.parse_args()
    print(json.dumps(evaluate(json.loads(args.evidence.read_text(encoding='utf8')) if args.evidence else []),ensure_ascii=False,indent=2))
