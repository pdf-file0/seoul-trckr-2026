/* Newest from GitHub first; the saved copy only when there is no signal (underground) or it takes over 5 s. Both cities' maps are saved ahead, so Shanghai opens without a connection too. */
const C='sttrk-2',PRE=['./','index.html','shanghai.js','map.json','map-sh.json','PressStart2P-Regular.ttf','VT323-Regular.ttf'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>Promise.all(PRE.map(u=>fetch(u,{cache:'no-cache'}).then(r=>r.ok&&c.put(new URL(u,self.registration.scope).href,r)).catch(()=>{})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('sttrk-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 e.respondWith((async()=>{const c=await caches.open(C),key=r.url.split(/[?#]/)[0];
  const net=fetch(r.mode==='navigate'?r.url:r,{cache:'no-cache'}).then(x=>{if(x.ok)c.put(key,x.clone());return x});
  net.catch(()=>{});
  const old=await c.match(key);if(!old)return net;
  return Promise.race([net.catch(()=>old),new Promise(ok=>setTimeout(()=>ok(old),5000))])})())});
