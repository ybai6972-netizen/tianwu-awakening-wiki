const { chromium } = require('playwright');
const assert = require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
  for(const width of [320,390,768,1440]){
   const page=await browser.newPage({viewport:{width,height:900}});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto('http://127.0.0.1:8765/tianwu-awakening-wiki/canon.html',{waitUntil:'networkidle'});
   await page.waitForFunction(()=>document.querySelector('#status')?.textContent.includes('顯示'));
   assert.equal(await page.locator('#work option').count(),1);
   assert.equal(await page.locator('#counts .count').count(),4);
   assert.match(await page.locator('#status').innerText(),/顯示 0 筆/);
   await page.locator('#kind').selectOption('entities');
   assert.match(await page.locator('#status').innerText(),/顯示 0 筆/);
   await page.locator('#query').fill('不存在的詞');
   assert.match(await page.locator('#status').innerText(),/顯示 0 筆/);
   assert.match(await page.locator('#results').innerText(),/尚無已接受的正典條目/);
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
   assert.equal(overflow,false,'canon page must not overflow horizontally at '+width+'px');
   assert.deepEqual(errors,[],'canon page must not throw browser errors');
   await page.close();
  }
  require('node:fs').writeFileSync('_site/canon-e2e-report.json',JSON.stringify({status:'passed',viewports:[320,390,768,1440],checks:['static accepted canon load','counts','type filter','search filter','empty-state integrity','no horizontal overflow','no browser errors']},null,2));
  console.log('Canon E2E passed at 320/390/768/1440px: load, counts, filters, empty state, overflow and browser errors.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
