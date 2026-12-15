const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async()=>{
 const browser=await chromium.launch({headless:true});
 const errors=[];
 try{
  for(const viewport of [{width:1440,height:900},{width:390,height:844},{width:320,height:720}]){
   const page=await browser.newPage({viewport});
   page.on('pageerror',e=>errors.push(e.message));
   await page.goto('http://127.0.0.1:8765/import.html',{waitUntil:'networkidle'});
   assert.match(await page.locator('h1').innerText(),/TXT 匯入工作台/);
   const schemaResponse=await page.request.get('http://127.0.0.1:8765/source-import.schema.json');
   assert.equal(schemaResponse.status(),200);
   const schema=await schemaResponse.json();
   assert.equal(schema.properties.schema_version.const,'gnlep-source-import/v1');
   const baseSchemaResponse=await page.request.get('http://127.0.0.1:8765/tianwu-awakening-wiki/source-import.schema.json');
   assert.equal(baseSchemaResponse.status(),200,'schema must also resolve under the GitHub Pages repository base path');
   assert.ok(await page.locator('#export').isDisabled());
   await page.locator('#file').setInputFiles({
    name:'測試小說.txt',mimeType:'text/plain',
    buffer:Buffer.from('作品前言\n第1章 初始\n第一章正文：天地初開。\n\n第2章：啟程\n第二章正文：踏上旅程。','utf8')
   });
   await page.waitForFunction(()=>document.querySelector('#export')&&!document.querySelector('#export').disabled);
   assert.equal(await page.locator('#chapters').innerText(),'3','preface plus two chapter headings are preserved');
   assert.match(await page.locator('#preview').innerText(),/前言／序文/);
   assert.match(await page.locator('#preview').innerText(),/第1章 初始/);
   assert.match(await page.locator('#preview').innerText(),/第2章：啟程/);
   assert.match(await page.locator('#status').innerText(),/SHA-256/);
   const width=await page.evaluate(()=>document.documentElement.scrollWidth);
   assert.ok(width<=viewport.width+1,'no horizontal overflow at '+viewport.width+'px');
   const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#export').click()]);
   const filePath=await download.path();
   const pkg=JSON.parse(fs.readFileSync(filePath,'utf8'));
   fs.writeFileSync('_site/import-e2e-package.json',JSON.stringify(pkg,null,2));
   assert.equal(pkg.schema_version,'gnlep-source-import/v1');
   assert.equal(pkg.source.file_name,'測試小說.txt');
   assert.equal(pkg.source.encoding,'base64');
   assert.ok(pkg.source.raw_base64.length>0);
   assert.equal(pkg.chapters[0].source_start_byte,0);
   assert.equal(pkg.chapters[2].source_end_byte,pkg.source.byte_size);
   assert.equal(pkg.chapter_count,3);
   assert.equal(pkg.chapters[0].chapterKey,'preface');
   assert.ok(!Object.hasOwn(pkg.chapters[0],'body'),'package must not duplicate preface text');
   assert.match(await page.locator('#preview').innerText(),/作品前言/);
   assert.equal(pkg.chapters[1].chapterKey,'1');
   assert.equal(pkg.chapters[2].chapterKey,'2');
   assert.match(pkg.source.sha256,/^[a-f0-9]{64}$/);
   assert.match(pkg.chapters[1].sha256,/^[a-f0-9]{64}$/);
   assert.ok(!Object.hasOwn(pkg.chapters[2],'body'),'package must not duplicate full chapter text');
   assert.match(await page.locator('#preview').innerText(),/第二章正文/);
   await page.locator('#reset').click();
   assert.equal(await page.locator('#chapters').innerText(),'0');
   assert.ok(await page.locator('#export').isDisabled());
   await page.close();
  }
  assert.deepEqual(errors,[],'import page must not throw browser errors');
  fs.writeFileSync('_site/import-e2e-report.json',JSON.stringify({status:'passed',viewports:[1440,390,320],checks:['UTF-8 TXT input','chapter splitting','source SHA-256','per-chapter SHA-256','versioned JSON export','reset','responsive no-overflow'],chapters:3,preface_preserved:true},null,2));
  console.log('TXT import E2E passed at 1440, 390 and 320px: parsing, hashes, JSON export and reset.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
