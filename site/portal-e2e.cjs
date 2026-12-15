const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async()=>{
 const browser=await chromium.launch({headless:true});
 const errors=[];
 try{
  for(const viewport of [{width:1440,height:900},{width:390,height:844}]){
   const page=await browser.newPage({viewport});
   page.on('pageerror',e=>errors.push(e.message));
   const requested=[];
   page.on('request',r=>requested.push(r.url()));
   await page.goto('http://127.0.0.1:8765/',{waitUntil:'networkidle'});
   await page.waitForSelector('#novels .novel-card .go');
   assert.match(await page.locator('#novels').innerText(),/天物覺醒：我能刻印一切/);
   assert.equal(await page.locator('#wiki-links .link-card').count(),16,'all encyclopedia routes are rendered');
   const width=await page.evaluate(()=>document.documentElement.scrollWidth);
   assert.ok(width<=viewport.width+1,'portal has no horizontal overflow at '+viewport.width+'px');
   if(viewport.width>600){
    await page.locator('#wiki-links a[href*="#/characters"]').click();
    await page.waitForURL(/#\/characters$/);
    assert.match(await page.locator('#app').innerText(),/人物百科/,'character index route opens');
    await page.goto('http://127.0.0.1:8765/',{waitUntil:'networkidle'});
   }
   await page.locator('#globalSearch').fill('在下 盡飛塵');
   await page.locator('#searchBtn').click();
   await page.waitForSelector('#globalResults .result a',{timeout:20000});
   assert.match(await page.locator('#globalResults .result').first().innerText(),/第1章/,'exact title/body search returns chapter 1');
   assert.match(await page.locator('#globalResults .result a').first().getAttribute('href'),/chapters\/1\.html$/);
   assert.ok(!requested.some(u=>u.includes('/data/chapters.json')),'portal search must not download full-book chapters.json');
   await page.close();
  }
  assert.deepEqual(errors,[],'portal must not throw browser errors');
  fs.writeFileSync('_site/portal-e2e-report.json',JSON.stringify({status:'passed',viewports:[1440,390],suites:['catalog','16 wiki routes','responsive layout','lazy exact full-text search','no full-book chapters.json request']},null,2));
  console.log('Portal E2E passed: desktop/mobile layout, catalog, 16 wiki routes, lazy exact full-text search.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
