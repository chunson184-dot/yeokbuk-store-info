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
<script>
(function(){
var mid='MEASUREMENT_ID', key='oo_analytics_consent_v2_'+mid, enabled=false;
window.dataLayer=window.dataLayer||[];
function gtag(){window.dataLayer.push(arguments);}
var loaded=false;
function start(){
 if(enabled)return; enabled=true; window['ga-disable-'+mid]=false;
 if(loaded)return; loaded=true;
 gtag('js',new Date());
 gtag('config',mid,{allow_google_signals:false,allow_ad_personalization_signals:false});
 var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+mid;document.head.appendChild(s);
}
var choice=null;
function read(){if(choice!==null)return choice;try{return localStorage.getItem(key);}catch(e){return null;}}
function choose(v){choice=v;try{localStorage.setItem(key,v);}catch(e){} if(v==='yes'){start();}else{enabled=false;window['ga-disable-'+mid]=true;} document.dispatchEvent(new CustomEvent('oo-consent-change',{detail:v}));}
if(read()==='yes')start();
document.addEventListener('DOMContentLoaded',function(){
 var p=document.createElement('section');p.setAttribute('aria-label','방문 분석 설정');
 p.style.cssText='padding:12px;text-align:center;font-size:13px';
 p.innerHTML='<p style="margin:0 0 8px">방문 통계 수집 안내 (선택 사항)</p><button type="button" style="padding:7px 14px;border:1px solid #bcb5aa;border-radius:6px;background:#fff;color:#333">허용</button> <button type="button" style="padding:7px 14px;border:1px solid #bcb5aa;border-radius:6px;background:#fff;color:#333">허용 안 함</button><details style="margin:8px auto;max-width:680px"><summary>자세히 보기</summary><p>선택적 방문 분석: 동의 시 Google Analytics로 방문 경로, 페이지 및 링크 클릭, 기기·쿠키 정보를 분석합니다. 동의 시 Cloudflare 수집 서버에도 방문 출처 분류, 무작위 페이지 세션 ID, 전화·지도·예약 링크 클릭 정보가 전송됩니다. 요청 IP는 남용 방지용 단기 해시 처리에 사용됩니다. 분석 정보는 Google 및 Cloudflare에 전송되며 방문 분석 설정에서 언제든 동의를 철회할 수 있습니다. 거부해도 매장 안내를 이용할 수 있습니다. <a href="https://policies.google.com/privacy">Google 개인정보처리방침</a></p></details>';
 var b=p.querySelectorAll('button');b[0].onclick=function(){choose('yes');};b[1].onclick=function(){choose('no');};
 var status=document.createElement('p');status.setAttribute('aria-live','polite');p.appendChild(status);
 function render(){
  var v=read();status.textContent=v==='yes'?'방문 분석 동의됨':v==='no'?'방문 분석 거부됨':'방문 분석 선택';
  p.style.cssText='padding:12px;text-align:center;font-size:13px;background:#fff;color:#222;';

 }
 b[0].onclick=function(){choose('yes');render();};b[1].onclick=function(){choose('no');render();};
 document.body.appendChild(p);render();
 window.addEventListener('storage',function(e){if(e.key===key||e.key===null){choice=null;if(read()==='yes')start();else{enabled=false;window['ga-disable-'+mid]=true;}render();}});
});
document.addEventListener('click',function(e){
 if(!enabled||window['ga-disable-'+mid])return;
 var a=e.target.closest('a[href]');if(!a)return;
 var u=new URL(a.href,location.href),n=null;
 if(u.protocol==='tel:')n='oo_phone_click';
 else if(['naver.me','place.naver.com','m.place.naver.com'].includes(u.hostname))n='oo_place_click';
 else if((u.hostname==='www.google.com'&&(u.pathname.startsWith('/maps/dir')||u.pathname.startsWith('/maps/place/')))||u.hostname==='map.naver.com')n='oo_directions_click';
 if(n)gtag('event',n);
});
})();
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
