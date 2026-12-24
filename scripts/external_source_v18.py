"""V18: generate a reviewable external listing pack; never submit external edits."""
import json
from pathlib import Path
from html.parser import HTMLParser
ROOT = Path(__file__).resolve().parents[1]
class SchemaParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.active=False; self.buf=[]; self.objects=[]
    def handle_starttag(self, tag, attrs):
        if tag=="script" and dict(attrs).get("type")=="application/ld+json":
            self.active=True; self.buf=[]
    def handle_data(self, data):
        if self.active: self.buf.append(data)
    def handle_endtag(self, tag):
        if tag=="script" and self.active:
            self.objects.append(json.loads("".join(self.buf))); self.active=False
def build(root=ROOT):
    p=SchemaParser(); p.feed((root/"index.html").read_text(encoding="utf-8"))
    s=next(x for x in p.objects if x.get("@type")=="Restaurant")
    baseline=json.loads((root/"data/external_source_v18.json").read_text(encoding="utf-8"))
    assert s["address"]["streetAddress"]=="명지로 31, 103호"
    assert s["telephone"]=="+82-31-326-0018"
    assert "https://naver.me/5YS2PoGa" in s["sameAs"]
    assert all(x in s["description"] for x in ["신동진","국내산 고춧가루","3시간 무료주차","리필","지역화폐"])
    assert all(x not in s["description"] for x in ["창가석","제로페이","애플페이"])
    menu=[{"name":m["name"],"price_krw":m["offers"]["price"],"image":m.get("image")} for sec in s["hasMenu"]["hasMenuSection"] for m in sec["hasMenuItem"]]
    assert len(menu)==12 and len(s["image"])==9
    for url in s["image"]:
        assert url.startswith(s["url"])
        assert (root/url.removeprefix(s["url"])).is_file()
    return {"status":"READY_FOR_OWNER_REVIEW_NOT_SUBMITTED","name":s["name"],"address":s["address"],"telephone":s["telephone"],"website":s["url"],"description":s["description"],"hours":s["openingHoursSpecification"],"menu":menu,"photos":s["image"],"naver":"https://naver.me/5YS2PoGa","external":baseline["external"],"baseline":baseline["baseline"]}
if __name__=="__main__":
    print(json.dumps(build(),ensure_ascii=False,indent=2))
