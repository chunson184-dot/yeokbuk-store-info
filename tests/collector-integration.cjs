const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const http=require('node:http');
const fs=require('node:fs');
(async()=>{
 const server=http.createServer((req,res)=>{const p=new URL(req.url,'http://localhost').pathname;if(p==='/'||p==='/index.html'){res.setHeader('Content-Type','text/html');res.end(fs.readFileSync('index.html'));}else if(p==='/only-one-collector.js'){res.setHeader('Content-Type','text/javascript');res.end(fs.readFileSync('only-one-collector.js'));}else{res.statusCode=404;res.end();}});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({headless:true});
 try{
 const page=await browser.newPage({viewport:{width:390,height:844}});
 const events=[];
 await page.route('https://www.googletagmanager.com/**',r=>r.fulfill({body:'',contentType:'text/javascript'}));
 await page.route('https://only-one-collector.only-one-yeokbuk.workers.dev/e',async r=>{events.push(JSON.parse(r.request().postData()));await r.fulfill({status:204,headers:{'Access-Control-Allow-Origin':'*'}});});
 const url='http://127.0.0.1:'+server.address().port+'/?utm_source=chatgpt.com&utm_campaign=test';
 await page.addInitScript(()=>localStorage.setItem('oo_analytics_consent_G-TPTFL7XV24','yes'));
 await page.goto(url);
 await page.waitForTimeout(300);
 assert.equal(events.length,0);
 const panel=page.getByRole('region',{name:'방문 분석 설정'});
 assert.equal(await panel.evaluate(e=>getComputedStyle(e).position),'fixed');
 await page.getByRole('button',{name:'분석 동의',exact:true}).click();
 await page.waitForFunction(()=>document.body.textContent.includes('방문 분석 동의됨'));
 await page.waitForTimeout(300);
 assert.equal(events.length,1);assert.equal(events[0].type,'arrival');assert.equal(events[0].utm_campaign,'test');assert.equal(events[0].utm_source,'chatgpt.com');
 await page.evaluate(()=>{const a=document.querySelector('a[href^="tel:"]');a.addEventListener('click',e=>e.preventDefault());a.click();});
 await page.waitForTimeout(300);assert.equal(events.length,2);assert.equal(events[1].type,'call_click');assert.equal(events[1].session_id,events[0].session_id);
 await page.getByRole('button',{name:'분석 거부',exact:true}).click();
 await panel.getByText('방문 분석 거부됨',{exact:true}).waitFor();
 await page.evaluate(()=>document.querySelector('a[href^="tel:"]').click());
 await page.waitForTimeout(300);assert.equal(events.length,2);
 await page.reload();await page.waitForTimeout(300);assert.equal(events.length,2);
 await page.getByRole('button',{name:'분석 동의',exact:true}).click();await page.waitForTimeout(300);assert.equal(events.length,3);
 console.log('PASS consent renewal, QA arrival, call, withdrawal, reload, reconsent');
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
