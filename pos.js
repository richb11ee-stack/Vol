/* 바이낸스 선물 포지션 보기. "포지션" 단추를 누르거나 이미 연결해 둔 사람만 불러옴.
   - 읽기만 함: 바이낸스에 보내는 요청은 "내 포지션 알려줘"(v2/account.position) 하나뿐. 주문, 취소, 출금 코드는 없음
   - 키는 이 기기(IndexedDB)에만 저장하고 바이낸스 말고는 아무 데도 보내지 않음. 시크릿은 서명만 할 수 있고 다시 꺼내 볼 수 없는 모양(extractable:false)으로 저장 */
(()=>{'use strict';
const H=window.POSH,URL_='wss://ws-fapi.binance.com/ws-fapi/v1',ASK='v2/account.position',EVERY=3000;
class Bad extends Error{constructor(m,stop){super(m);this.stop=stop}}
const WHY=j=>{const c=j.error?.code;if(c===-2015){const ip=(String(j.error.msg).match(/request ip: ?([0-9a-f.:]+)/i)||[])[1];return new Bad('바이낸스가 키를 안 받아줬어요. 키를 끝까지 복사했는지, 읽기 권한이 켜져 있는지'+(ip?`, IP 제한이 ${ip}와 맞는지`:', IP 제한이 없는지')+' 확인해 주세요',true)}
if(c===-1022)return new Bad('시크릿 키가 틀렸어요. 다시 복사해 주세요',true);if(c===-2014)return new Bad('API 키 모양이 틀렸어요. 다시 복사해 주세요',true);if(j.status===429||j.status===418||c===-1003)return new Bad('바이낸스 요청이 많아 잠깐 쉬어요');return new Bad('바이낸스가 답을 못 줬어요 ('+(c||j.status)+')')};
/* 연결 하나로 묻고 답 받기 */
let ws=null,opening=null,n=0,off=0;const wait=new Map(),drop=()=>{const w=ws;ws=opening=null;if(w){w.onclose=w.onmessage=null;try{w.close()}catch(e){}}for(const p of wait.values())p.no(new Bad('연결이 끊겼어요'));wait.clear()};
const open=()=>ws?.readyState===1?Promise.resolve(ws):opening||=new Promise((ok,no)=>{const w=new WebSocket(URL_),t=setTimeout(()=>{w.onopen=w.onclose=null;w.close();opening=null;no(new Bad('바이낸스에 연결이 안 돼요'))},8000);
w.onopen=()=>{clearTimeout(t);ws=w;opening=null;ok(w)};w.onclose=()=>{clearTimeout(t);if(ws===w)drop();else{opening=null;no(new Bad('바이낸스에 연결이 안 돼요'))}};w.onmessage=e=>{let j;try{j=JSON.parse(e.data)}catch(x){return}const p=wait.get(j.id);if(p){wait.delete(j.id);p.ok(j)}}});
const hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('');
async function ask(k){for(let turn=0;;turn++){const w=await open(),q={apiKey:k.key,recvWindow:6000,timestamp:Math.round(H.now()+off)};q.signature=hex(await crypto.subtle.sign('HMAC',k.secret,new TextEncoder().encode(Object.keys(q).sort().map(x=>x+'='+q[x]).join('&'))));
const j=await new Promise((ok,no)=>{const id='p'+(++n),t=setTimeout(()=>{wait.delete(id);if(ws===w)drop();no(new Bad('바이낸스 답이 늦어요'))},7000);wait.set(id,{ok:v=>{clearTimeout(t);ok(v)},no:e=>{clearTimeout(t);no(e)}});try{w.send(JSON.stringify({id,method:ASK,params:q}))}catch(e){wait.delete(id);clearTimeout(t);no(new Bad('연결이 끊겼어요'))}});
if(j.status===200&&Array.isArray(j.result))return tidy(j.result);
if(j.error?.code===-1021&&!turn){const a=Date.now(),r=await(await fetch('https://fapi.binance.com/fapi/v1/time',{cache:'no-store'})).json();const v=r.serverTime-(a+Date.now())/2-(H.now()-Date.now());if(Number.isFinite(v)){off=v;continue}}throw WHY(j)}}
/* 들고 있는 것만: 종목, 수량(롱 +, 숏 -), 평단, 지금 손익, 증거금 */
const tidy=r=>r.filter(p=>+p.positionAmt&&+p.entryPrice>0&&/^[A-Z0-9_]{3,30}$/.test(p.symbol)).map(p=>({s:p.symbol.replace(/USDT$/,''),a:+p.positionAmt*(p.positionSide==='SHORT'&&+p.positionAmt>0?-1:1),e:+p.entryPrice,u:+(p.unRealizedProfit??p.unrealizedProfit)||0,m:+p.positionInitialMargin||+p.initialMargin||0})).sort((x,y)=>Math.abs(y.a*y.e)-Math.abs(x.a*x.e));
/* 키 보관 */
const db=(mode,fn)=>new Promise((ok,no)=>{const o=indexedDB.open('pos',1);o.onupgradeneeded=()=>o.result.createObjectStore('k');o.onerror=()=>no(o.error);o.onsuccess=()=>{const t=o.result.transaction('k',mode),r=fn(t.objectStore('k'));t.oncomplete=()=>{o.result.close();ok(r.result)};t.onerror=t.onabort=()=>{o.result.close();no(t.error)}}});
let K=null,timer=0,fail=0,run=0;
async function loop(){clearTimeout(timer);const id=++run;if(!K||!H.main)return;if(!H.awake()){drop();timer=setTimeout(loop,1000);return}
try{const l=await ask(K);if(id!==run||!K)return;fail=0;H.set(l,'')}catch(e){if(id!==run||!K)return;fail++;if(e.stop){drop();H.set(null,e.message);return}if(fail>2)H.set(null,e.message||'포지션을 못 읽었어요')}
timer=setTimeout(loop,fail?Math.min(60000,3000*2**fail):EVERY)}
const begin=k=>{K=k;fail=0;try{localStorage.poson='1'}catch(e){}loop()};
function end(){K=null;run++;clearTimeout(timer);drop();try{localStorage.removeItem('poson');localStorage.removeItem('pos')}catch(e){}H.set([],'');return db('readwrite',s=>s.delete('key')).catch(()=>{})}
/* 연결 창 */
function sheet(){document.getElementById('psd')?.remove();const d=document.createElement('div');d.id='psd';d.setAttribute('role','dialog');d.setAttribute('aria-label','바이낸스 포지션 보기');const on=!!K;
d.innerHTML=`<div><h3>바이낸스 포지션 보기</h3>${on?`<p>연결돼 있어요. 들고 있는 종목의 평단과 손익이 차트에 선으로 떠요.</p><p class="er" role="alert"></p><div class="r"><button data-x="no">닫기</button><button data-x="del">연결 끊기</button></div>`:`<ol><li>바이낸스 <b>API 관리</b>에서 <b>시스템 생성</b> 키를 새로 만들어요</li><li>권한은 <b>읽기</b>만 켜요. <b>선물 거래, 출금은 절대 켜지 마세요</b></li><li>나온 키 두 개를 아래에 붙여 넣어요</li></ol><label for="p1">API 키</label><input id="p1" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"><label for="p2">시크릿 키</label><input id="p2" type="password" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"><p class="s">키는 이 기기에만 저장되고 바이낸스로만 보내요. 이 앱에는 주문하거나 돈을 옮기는 기능이 없어요.</p><p class="er" role="alert"></p><div class="r"><button data-x="no">닫기</button><button class="y" data-x="ok">연결</button></div>`}</div>`;
const g=q=>d.querySelector(q),E=t=>{g('.er').textContent=t},shut=()=>{for(const i of d.querySelectorAll('input'))i.value='';d.remove()};if(on&&H.err())E(H.err());
d.addEventListener('click',async e=>{if(e.target===d)return shut();const b=e.target.closest('button'),x=b?.dataset.x;if(!x)return;if(x==='no')return shut();
if(x==='del'){if(!b.dataset.y){b.dataset.y=1;b.textContent='한 번 더 누르면 끊어요';return}await end();shut();return H.say('연결을 끊고 키를 지웠어요')}
const key=g('#p1').value.trim(),sec=g('#p2').value.trim(),good=/^[A-Za-z0-9]{40,128}$/;if(!good.test(key)||!good.test(sec))return E('키가 비었거나 덜 복사됐어요. 두 칸 모두 끝까지 붙여 넣어 주세요');if(key===sec)return E('두 칸에 같은 키를 넣었어요. 아래 칸에는 시크릿 키를 넣어 주세요');b.disabled=true;E('확인하는 중이에요');
try{const secret=await crypto.subtle.importKey('raw',new TextEncoder().encode(sec),{name:'HMAC',hash:'SHA-256'},false,['sign']),k={key,secret},l=await ask(k);await db('readwrite',s=>s.put(k,'key'));navigator.storage?.persist?.().catch(()=>{});shut();begin(k);H.set(l,'');H.say(l.length?`연결됐어요. ${l.length}종목 들고 있어요`:'연결됐어요. 지금은 들고 있는 게 없어요')}catch(x){drop();E(x instanceof Bad?x.message:'이 브라우저에서는 연결하지 못했어요')}finally{b.disabled=false}});
document.body.append(d)}
/* 저장해 둔 키를 읽어 시작. 다른 칸이나 다른 탭에서 끊었으면 여기서도 바로 멈춤 */
const sync=()=>H.on()?db('readonly',s=>s.get('key')).then(k=>{if(k&&H.on())begin(k);else if(!k){try{localStorage.removeItem('poson')}catch(e){}H.set([],'')}},()=>{}):Promise.resolve().then(()=>{K=null;run++;clearTimeout(timer);drop()}),ready=sync();
window.POS={sync,open:()=>ready.then(sync).then(sheet)};
})();
