/* 앱 화면을 폰에 저장해 두고, 켤 때 인터넷을 기다리지 않고 바로 띄움. 띄운 뒤에 새 버전이 있는지 확인해서 바꿔 둠.
   시세, 일정, 목소리 파일은 여기서 건드리지 않음 */
const BOX='app',ROOT=new URL('./',self.location).href,GOOD=t=>t.length>2e4&&t.includes('거래량 알림')&&t.trimEnd().endsWith('</html>');
/* 저장할 이름: 첫 화면은 하나로, 큰 차트는 v 번호까지. 나머지 주소는 null */
const keyOf=u=>{const x=new URL(u);if(x.origin!==self.location.origin||!x.href.startsWith(ROOT))return null;const p=x.pathname.slice(new URL(ROOT).pathname.length);if(p===''||p==='index.html')return ROOT;const v=x.searchParams.get('v');return p==='btc.html'&&v?ROOT+'btc.html?v='+v:null};
/* 끊긴 인터넷에서 끝없이 기다리면 다음 확인까지 막히므로 10초면 포기 */
const pull=async k=>{const r=await fetch(k,{cache:'no-cache',signal:AbortSignal.timeout(1e4)});if(!r.ok||r.redirected||r.type!=='basic')throw Error('bad');return r};
/* 새 버전 확인: 첫 화면과 그에 맞는 큰 차트를 둘 다 받은 뒤에만 한꺼번에 바꿈 */
let busy=null;const renew=()=>busy||(busy=(async()=>{const box=await caches.open(BOX),r=await pull(ROOT),t=await r.clone().text();if(!GOOD(t))throw Error('bad');
const v=(t.match(/btc\.html\?v=(\d+)/)||[])[1],b=v&&ROOT+'btc.html?v='+v,old=await box.match(ROOT),same=old&&await old.text()===t;if(b&&!await box.match(b)){const q=await pull(b);if((await q.clone().text()).length<2e4)throw Error('bad');await box.put(b,q)}
if(same)return false;await box.put(ROOT,r);for(const k of await box.keys())if(k.url!==ROOT&&k.url!==b)await box.delete(k);if(old)for(const c of await self.clients.matchAll({type:'window'}))c.postMessage('newapp');return true})().finally(()=>{busy=null}));
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(renew().catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(clients.claim()));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||e.request.mode!=='navigate')return;const k=keyOf(e.request.url);if(!k)return;
e.respondWith((async()=>{const h=await caches.open(BOX).then(b=>b.match(k)).catch(()=>null);return h||fetch(e.request)})());if(k===ROOT)e.waitUntil(new Promise(r=>setTimeout(r,1500)).then(renew).catch(()=>{}))});
self.addEventListener('push',e=>{let d={title:'거래량 알림',body:''};try{d=e.data.json()}catch(x){}e.waitUntil(self.registration.showNotification(d.title,{body:d.body,icon:'icon.png',silent:false}))});
/* 켜져 있는 앱이 있으면 그 화면을 앞으로. 새로 열면 뒤로 갈 화면이 쌓여서 왼쪽에서 밀 때 예전 화면이 나옴 */
self.addEventListener('notificationclick',e=>{e.notification.close();e.waitUntil((async()=>{for(const c of await clients.matchAll({type:'window',includeUncontrolled:true}))if(keyOf(c.url)===ROOT)try{if(await c.focus())return}catch(x){}return clients.openWindow('./')})())});
