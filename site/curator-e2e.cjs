const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:8765/curator.html',{waitUntil:'networkidle'});
  await page.waitForFunction(()=>document.querySelectorAll('#work option').length>0);
  await page.waitForFunction(()=>document.querySelectorAll('#chapter option').length>0);
  const chapterValue=await page.locator('#chapter option').first().getAttribute('value');
  assert.ok(chapterValue,'chapter manifest options must have stable slugs');
  await page.locator('#chapter').selectOption(chapterValue);
  await page.locator('#load').click();
  await page.waitForFunction(()=>document.querySelector('#source').textContent.length>10);
  const sourceLength=await page.locator('#source').evaluate(el=>el.textContent.length);
  assert.ok(sourceLength>10,'one chapter text must be loaded');
  await page.evaluate(()=>{
   const node=document.querySelector('#source').firstChild;
   const start=Math.max(0,node.textContent.search(/\S/));
   const range=document.createRange();range.setStart(node,start);range.setEnd(node,Math.min(start+2,node.textContent.length));
   const sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);
   document.querySelector('#source').dispatchEvent(new MouseEvent('mouseup',{bubbles:true}));
  });
  await page.locator('#f_id').fill('e2e-sample-entity');
  await page.locator('#f_name').fill('E2E證據測試');
  await page.locator('#add').click();
  assert.equal(await page.locator('#recordCount').innerText(),'1','selected quote must become a review record');
  assert.equal(await page.locator('#export').isEnabled(),true,'export must enable after a record is added');
  await page.locator('#reviewStatus').selectOption('accepted');
  await page.locator('#export').click();
  assert.match(await page.locator('#message').innerText(),/覆核者與覆核時間/,'accepted cannot export without reviewer and timestamp');
  await page.locator('#reviewStatus').selectOption('draft');
  const downloadPromise=page.waitForEvent('download');
  await page.locator('#export').click();
  const download=await downloadPromise;
  assert.match(download.suggestedFilename(),/\.review\.json$/,'review package exports as JSON');
  assert.deepEqual(errors,[],'curator must not throw browser errors');
  require('node:fs').writeFileSync('_site/curator-e2e-report.json',JSON.stringify({status:'passed',suites:['single chapter fetch','source quote selection','evidence record','accepted-state guard','JSON export']},null,2));
  console.log('Curator E2E passed: single chapter fetch, source quote selection, evidence record, accepted-state guard, JSON export.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
