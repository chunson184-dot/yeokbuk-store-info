const {chromium}=require('playwright');
const http=require('node:http');
const fs=require('node:fs');
(async()=>{
 const server=http.createServer((req,res)=>{res.setHeader('Content-Type','text/html; charset=utf-8');res.end(fs.readFileSync('index.html'));});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 let browser;
 try{
 browser=await chromium.launch({headless:true});
 const page=await browser.newPage();
 const response=page.waitForResponse(r=>/google-analytics\.com\/(g\/)?collect/.test(r.url())&&r.url().includes('G-TPTFL7XV24'),{timeout:60000});
 await page.goto('http://127.0.0.1:'+server.address().port+'/?utm_source=only_one_qa&utm_medium=test&utm_campaign=ga4_transport_probe');
 await page.getByRole('button',{name:'분석 동의'}).click();
 const r=await response;
 if(!r.ok())throw Error('GA4 HTTP '+r.status());
 console.log('GA4 transport HTTP '+r.status()+'; synthetic QA only; report ingestion not verified');
 }finally{if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1;});
