const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
 const page=await browser.newPage();
 let loads=0;
 await page.route('https://www.googletagmanager.com/**',async route=>{loads++;await route.fulfill({contentType:'application/javascript',body:''});});
 await page.goto(pathToFileURL(path.resolve('index.html')).href);
 await page.getByRole('button',{name:'분석 동의'}).waitFor();
 assert.equal(loads,0);
 await page.getByRole('button',{name:'분석 동의'}).click();
 await page.waitForFunction(()=>document.querySelector('script[src*="googletagmanager.com/gtag/js"]'));
 await page.waitForTimeout(300);
 assert.equal(loads,1);
 await page.evaluate(()=>{const a=document.querySelector('a[href^="tel:"]');a.addEventListener('click',e=>e.preventDefault());a.click();});
 assert.ok(await page.evaluate(()=>window.dataLayer.some(x=>x[0]==='event'&&x[1]==='oo_phone_click')));
 await page.getByRole('button',{name:'분석 거부'}).click();
 assert.ok(await page.evaluate(()=>window['ga-disable-G-TPTFL7XV24']===true));
 await page.reload();
 await page.waitForLoadState('load');
 await page.getByRole('button',{name:'분석 동의'}).waitFor();
 assert.equal(await page.locator('script[src*="googletagmanager.com/gtag/js"]').count(),0);
 assert.equal(loads,1);
 console.log('Browser consent and click checks passed');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
