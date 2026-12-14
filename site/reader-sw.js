/* NXB Reader offline support — same-origin only */
const CACHE='nxb-reader-shell-v1';
const SHELL=['/tianwu-awakening-wiki/','/tianwu-awakening-wiki/reader.webmanifest','/tianwu-awakening-wiki/assets/immersive-reader.js'];
self.addEventListener('install',event=>{event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('nxb-reader-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url);
 if(req.method!=='GET'||url.origin!==self.location.origin)return;
 if(req.mode==='navigate'){
  event.respondWith(fetch(req).then(res=>{if(res.ok){const copy=res.clone();caches.open(CACHE).then(c=>c.put(req,copy))}return res}).catch(()=>caches.match(req).then(hit=>hit||caches.match('/tianwu-awakening-wiki/'))));
  return;
 }
 if(url.pathname.startsWith('/tianwu-awakening-wiki/assets/')||url.pathname.endsWith('.webmanifest')){
  event.respondWith(caches.match(req).then(hit=>hit||fetch(req).then(res=>{if(res.ok)caches.open(CACHE).then(c=>c.put(req,res.clone()));return res})));
 }
});