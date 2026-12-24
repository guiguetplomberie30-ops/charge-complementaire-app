const C="charge-v1798095749",A="charge-audio",F=["./","./index.html","./manifest.webmanifest","./icon-192.png","./icon-512.png","./ocr/tesseract.min.js","./ocr/worker.min.js","./ocr/tesseract-core-lstm.wasm.js","./ocr/tesseract-core-simd-lstm.wasm.js","./ocr/eng.traineddata.gz","./vues/ext.webp","./vues/ext_id.png","./vues/drv.webp","./vues/drv_id.png","./vues/mur.webp","./vues/mur_id.png","./vues/cas.webp","./vues/cas_id.png","./vues/gai.webp","./vues/gai_id.png","./vues/hyd.webp","./vues/hyd_id.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(u=>new Request(u,{cache:"reload"})))));self.skipWaiting()});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x!==A).map(x=>caches.delete(x)))));self.clients.claim()});
self.addEventListener("fetch",e=>{const q=e.request,u=new URL(q.url);if(q.method!=="GET")return;
 if(u.origin===location.origin&&/\/version\.json$/.test(u.pathname))return;
 if(u.origin===location.origin&&/\/audio\//.test(u.pathname)){e.respondWith(caches.open(A).then(c=>c.match(q.url).then(m=>m||fetch(q).then(r=>{if(r.status===200)c.put(q.url,r.clone());return r}))));return}
 const nav=q.mode==="navigate";
 e.respondWith(fetch(nav?new Request(u.origin+u.pathname,{cache:"no-store"}):q).then(r=>{if(r.ok||r.type==="opaque"){const cp=r.clone();caches.open(C).then(c=>c.put(nav?"./":q,cp))}return r}).catch(()=>caches.match(nav?"./":q,{ignoreSearch:true}).then(r=>r||(nav?caches.match("./index.html"):Response.error()))))});
