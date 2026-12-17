import hashlib
import json
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]

def catalog(root=ROOT):
    facts=json.loads((root/'data/store_information.json').read_text(encoding='utf8'))
    dishes=json.loads((root/'data/owner_menu_photos_v7.json').read_text(encoding='utf8'))['items']
    rows=[]
    for r in facts['photo_slots']:
        rows.append(dict(path='assets/images/'+r['filename'],sha256=r['sha256'],bytes=r['bytes'],
                         role=r['role'],archived=r['filename'] in ('menu_food.webp','menu_lunchbox.webp')))
    for r in dishes:
        rows.append(dict(path=r['public_path'],sha256=r['sha256'],bytes=r['bytes'],role='owner_menu_photo',archived=False))
    for r in rows:
        blob=(root/r['path']).read_bytes()
        if len(blob)!=r['bytes'] or hashlib.sha256(blob).hexdigest()!=r['sha256']:
            raise ValueError('Original integrity failure: '+r['path'])
    return rows

def compare(blob, rows):
    digest=hashlib.sha256(blob).hexdigest()
    match=next((r for r in rows if r['sha256']==digest and r['bytes']==len(blob)),None)
    return {'sha256':digest,'status':('ARCHIVED_MENU_MATCH' if match['archived'] else 'APPROVED_ORIGINAL_MATCH') if match else 'UNKNOWN_REENCODED_OR_OTHER',
            'matched_path':match['path'] if match else None,
            'note':'Exact bytes only. A nonmatch is not proof of a wrong branch. No provider photo update is implied.'}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('photo',type=Path,nargs='?')
    a=p.parse_args()
    rows=catalog()
    print(json.dumps(compare(a.photo.read_bytes(),rows) if a.photo else {'originals_verified':len(rows),'active':sum(not r['archived'] for r in rows),'archived':sum(r['archived'] for r in rows)},ensure_ascii=False,indent=2))
