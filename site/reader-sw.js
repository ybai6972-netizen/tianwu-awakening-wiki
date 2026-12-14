/* NXB Reader offline support v2 — caches visited chapters and static reader resources */
const CACHE='nxb-reader-shell-v2';
const SHELL=['/tianwu-awakening-wiki/','/tianwu-awakening-wiki/reader.webmanifest','/tianwu-awakening-wiki/assets/immersive-reader.js'];
async function trimChapterCache(cache,limit=80){
 const keys=await cache.keys();
 const chapters=keys.filter(r=>new URL(r.url).pathname.includes('/novels/')&&/\/chapters\/[^/]+\.html$/.test(new URL(r.url).pathname));
 while(chapters.length>limit){const old=chapters.shift();await cache.delete(old)}
}
self.addEventListener('install',event=>{event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('nxb-reader-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url);
 if(req.method!=='GET'||url.origin!==self.location.origin)return;
 if(req.mode==='navigate'){
  event.respondWith(
   fetch(req).then(res=>{
    if(res.ok){
     const copy=res.clone();
     caches.open(CACHE).then(async cache=>{await cache.put(req,copy);await trimChapterCache(cache)});
    }
    return res;
   }).catch(()=>caches.match(req).then(hit=>hit||caches.match('/tianwu-awakening-wiki/')))
  );
  return;
 }
 const staticResource=['style','script','font','image'].includes(req.destination)||url.pathname.endsWith('.css')||url.pathname.endsWith('.webmanifest')||(/\.json$/.test(url.pathname)&&!url.pathname.endsWith('/chapters.json'));
 if(staticResource){
  event.respondWith(caches.match(req).then(hit=>hit||fetch(req).then(res=>{if(res.ok)caches.open(CACHE).then(cache=>cache.put(req,res.clone()));return res})));
 }
});