"""Prepare HTML locally; never deploy or invent a measurement ID."""
import re, argparse
from pathlib import Path
def install(html, measurement_id):
    if not re.fullmatch(r"G-[A-Z0-9]{6,20}",measurement_id):
        raise ValueError("Valid GA4 measurement ID required")
    if "ONLY_ONE_TRAFFIC_V1" in html or "googletagmanager.com/gtag/js" in html:
        raise ValueError("Existing analytics tag: review rather than duplicate")
    if html.count("</head>")!=1:
        raise ValueError("Expected one head")
    tag = """<!-- ONLY_ONE_TRAFFIC_V1 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=MEASUREMENT_ID"></script>
<script>
window.dataLayer=window.dataLayer||[];
function gtag(){dataLayer.push(arguments);}
gtag('js',new Date());
gtag('config','MEASUREMENT_ID',{allow_google_signals:false,allow_ad_personalization_signals:false});
document.addEventListener('click',function(e){
  var a=e.target.closest('a[href]'); if(!a)return;
  var u=new URL(a.href,location.href), n=null;
  if(u.protocol==='tel:')n='oo_phone_click';
  else if(u.hostname==='naver.me'||u.hostname==='place.naver.com'||u.hostname==='m.place.naver.com')n='oo_place_click';
  else if((u.hostname==='www.google.com'&&u.pathname.startsWith('/maps/dir'))||u.hostname==='map.naver.com')n='oo_directions_click';
  if(n)gtag('event',n);
});
</script>
""".replace("MEASUREMENT_ID",measurement_id)
    return html.replace("</head>",tag+"</head>",1)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("measurement_id")
    p.add_argument("--input",default="index.html")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    src,dst=Path(a.input),Path(a.output)
    if src.resolve()==dst.resolve() or dst.exists(): raise ValueError("Use a new output file")
    dst.write_text(install(src.read_text(encoding="utf-8"),a.measurement_id),encoding="utf-8")
