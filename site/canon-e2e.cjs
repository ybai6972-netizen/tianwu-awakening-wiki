const { chromium } = require('playwright');
const assert = require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true});
 const widths=[320,360,375,390,414,768,1024,1280,1440];
 const empty={schema_version:'1.0.0',work_id:'tianwu',counts:{accepted_packages:0,entities:0,facts:0,relations:0},packages:[],entities:[],facts:[],relations:[]};
 const fixture={schema_version:'1.0.0',work_id:'tianwu',counts:{accepted_packages:1,entities:2,facts:1,relations:1},packages:[{package_id:'tianwu:1'}],
  entities:[
   {id:'lin-ye',name:'林夜',type:'character',description:'人物測試資料',provenance:{reviewer:'reviewer1',reviewed_at:'2026-12-15T10:00:00Z'},evidence:[{quote:'林夜踏入大殿',chapter_slug:'1',start:0,end:6}]},
   {id:'lin-family',name:'林家',type:'organization',description:'組織測試資料',provenance:{reviewer:'reviewer1',reviewed_at:'2026-12-15T10:00:00Z'},evidence:[{quote:'林家',chapter_slug:'1',start:0,end:2}]}
  ],
  facts:[{id:'fact-1',subject_id:'lin-ye',predicate:'出身',object:'林家',certainty:'explicit',provenance:{reviewer:'reviewer1',reviewed_at:'2026-12-15T10:00:00Z'},evidence:[{quote:'林夜',chapter_slug:'1',start:0,end:2}]}],
  relations:[{id:'relation-1',source_id:'lin-ye',predicate:'隸屬',target_id:'lin-family',certainty:'explicit',provenance:{reviewer:'reviewer1',reviewed_at:'2026-12-15T10:00:00Z'},evidence:[{quote:'林夜',chapter_slug:'1',start:0,end:2}]}]
 };
 try{
  for(const width of widths){
   const page=await browser.newPage({viewport:{width,height:900}});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   let fixtureMode=false;
   await page.route('**/accepted-canon.json',route=>route.fulfill({status:200,contentType:'application/json',body:JSON.stringify(fixtureMode?fixture:empty)}));
   await page.goto('http://127.0.0.1:8765/tianwu-awakening-wiki/canon.html',{waitUntil:'networkidle'});
   await page.waitForFunction(()=>document.querySelector('#status')?.textContent.includes('顯示'));
   assert.equal(await page.locator('#work option').count(),1);
   assert.equal(await page.locator('#counts .count').count(),4);
   assert.match(await page.locator('#status').innerText(),/顯示 0 筆/);
   assert.match(await page.locator('#results').innerText(),/尚無已接受的正典條目/);
   fixtureMode=true;await page.reload({waitUntil:'networkidle'});
   assert.match(await page.locator('#status').innerText(),/顯示 4 筆/);
   assert.equal(await page.locator('#results .card').count(),4);
   await page.locator('#kind').selectOption('entities');
   assert.match(await page.locator('#status').innerText(),/顯示 2 筆/);
   assert.equal(await page.locator('#results .card').count(),2);
   await page.locator('#query').fill('林夜');
   assert.match(await page.locator('#status').innerText(),/顯示 1 筆/);
   assert.equal(await page.locator('#results .card').count(),1);
   const href=await page.locator('#results .evidence a').first().getAttribute('href');
   assert.equal(href,'/tianwu-awakening-wiki/novels/tianwu/chapters/1.html');
   await page.locator('#query').fill('');
   await page.locator('#kind').selectOption('relations');
   assert.match(await page.locator('#status').innerText(),/顯示 1 筆/);
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
   assert.equal(overflow,false,'canon page must not overflow horizontally at '+width+'px');
   assert.deepEqual(errors,[],'canon page must not throw browser errors');
   await page.close();
  }
  require('node:fs').writeFileSync('_site/canon-e2e-report.json',JSON.stringify({status:'passed',viewports:widths,checks:['empty state','accepted entities/facts/relations render','type filter','text search','source chapter links','no horizontal overflow','no browser errors']},null,2));
  console.log('Canon E2E passed at '+widths.join('/')+'px: empty state, accepted data rendering, type/text filters, source links and responsive parity.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
