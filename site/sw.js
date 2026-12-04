
const V='86d88ed851',CORE=["./", "index.html", "maps.html", "flashcards.html", "questions.html", "progress.html", "notes.html", "guide.html", "offline.html", "manifest.webmanifest", "assets/style.css", "assets/mindmap.js", "assets/logo.svg", "assets/search.json", "assets/icon-192.png"],CC='frca-core-'+V,PC='frca-pages',AC='frca-assets';
self.addEventListener('install',e=>{e.waitUntil(caches.open(CC).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('frca-core-')&&k!==CC).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const put=(name,req,res)=>{if(res&&res.ok&&res.type==='basic'){const c=res.clone();caches.open(name).then(x=>x.put(req,c))}return res};
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>put(PC,r,res)).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('offline.html'))));return}
if(u.pathname.endsWith('/sw.js'))return;
e.respondWith(caches.match(r,{ignoreSearch:u.pathname.endsWith('.json')}).then(m=>{const net=fetch(r).then(res=>put(AC,r,res)).catch(()=>m);return m||net}))});
