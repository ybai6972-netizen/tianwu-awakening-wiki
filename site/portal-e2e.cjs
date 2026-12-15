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
    const routes=[
     ['characters','人物百科'],['organizations','勢力與組織'],['places','地理與場所'],['powers','天物與力量體系'],
     ['worlds','世界觀與法則'],['items','物品與裝備'],['events','劇情事件資料庫'],['timeline','劇情敘事順序／時間線'],
     ['foreshadowing','伏筆與線索'],['mysteries','謎團與未解問題'],['graph','候選實體共現索引'],['queue','逐章解析佇列'],
     ['coverage','章節完整度稽核'],['audit','全站功能實際驗收'],['modules','NEU v2.0 系統模組'],
     ['sources','來源與版本說明'],['changelog','網站更新紀錄']
    ];
    for(const [route,heading] of routes){
     await page.goto('http://127.0.0.1:8765/novels/tianwu/#/'+route,{waitUntil:'networkidle'});
     await page.waitForFunction(expected=>{const root=document.querySelector('#app');return !!root&&root.innerText.includes(expected)},heading,{timeout:15000});
     const body=await page.locator('#app').innerText();
     assert.ok(!/百科索引載入失敗|無法載入|載入失敗/.test(body),'route renders without data-load error: '+route);
    }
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
  fs.writeFileSync('_site/portal-e2e-report.json',JSON.stringify({status:'passed',viewports:[1440,390],routes_tested:['characters','organizations','places','powers','worlds','items','events','timeline','foreshadowing','mysteries','graph','queue','coverage','audit','modules','sources','changelog'],suites:['catalog','all 17 wiki routes','responsive layout','lazy exact full-text search','no full-book chapters.json request']},null,2));
  console.log('Portal E2E passed: desktop/mobile layout, catalog, all 17 wiki routes, lazy exact full-text search.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
