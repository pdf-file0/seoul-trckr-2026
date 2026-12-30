/* Newest from GitHub first; the saved copy only when there is no signal (underground) or it takes over 5 s. */
const C='sttrk-1';
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 e.respondWith((async()=>{const c=await caches.open(C),key=r.url.split(/[?#]/)[0];
  const net=fetch(r.mode==='navigate'?r.url:r,{cache:'no-cache'}).then(x=>{if(x.ok)c.put(key,x.clone());return x});
  net.catch(()=>{});
  const old=await c.match(key);if(!old)return net;
  return Promise.race([net.catch(()=>old),new Promise(ok=>setTimeout(()=>ok(old),5000))])})())});
