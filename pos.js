/* 바이낸스와 OKX 선물 포지션 보기. "포지션" 단추를 누르거나 이미 연결해 둔 사람만 불러옴.
   - 여기서는 읽기만 함: 바이낸스에는 "내 포지션 알려줘"(v2/account.position), OKX에는 로그인과 포지션 구독만 보냄. 주문은 주문 버튼을 켰을 때만 trade.js가 같은 키로 보냄. 출금 코드는 어디에도 없음
   - 키는 이 기기(IndexedDB)에만 저장하고 그 거래소 말고는 아무 데도 보내지 않음. 시크릿은 서명만 할 수 있고 다시 꺼내 볼 수 없는 모양(extractable:false)으로 저장 */
(()=>{'use strict';
const H=window.POSH;class Bad extends Error{constructor(m,stop){super(m);this.stop=stop}}
const sign=async(k,t)=>new Uint8Array(await crypto.subtle.sign('HMAC',k,new TextEncoder().encode(t))),num=v=>Number.isFinite(+v)?+v:0,big=l=>l.sort((x,y)=>Math.abs(y.a*y.e)-Math.abs(x.a*x.e));

/* ---- 바이낸스: 3초마다 물어봄 */
function Binance(put){const URL_='wss://ws-fapi.binance.com/ws-fapi/v1',ASK='v2/account.position',EVERY=3000;
const WHY=j=>{const c=j.error?.code;if(c===-2015){const ip=(String(j.error.msg).match(/request ip: ?([0-9a-f.:]+)/i)||[])[1];return new Bad('바이낸스가 키를 안 받아줬어요. 키를 끝까지 복사했는지, 읽기 권한이 켜져 있는지'+(ip?`, IP 제한이 ${ip}와 맞는지`:', IP 제한이 없는지')+' 확인해 주세요',true)}
if(c===-1022)return new Bad('시크릿 키가 틀렸어요. 다시 복사해 주세요',true);if(c===-2014)return new Bad('API 키 모양이 틀렸어요. 다시 복사해 주세요',true);if(j.status===429||j.status===418||c===-1003)return new Bad('바이낸스 요청이 많아 잠깐 쉬어요');return new Bad('바이낸스가 답을 못 줬어요 ('+(c||j.status)+')')};
let ws=null,opening=null,n=0,off=0,K=null,timer=0,fail=0,run=0,asking=0,hot=0,again=0,kt=[];const wait=new Map(),drop=()=>{const w=ws;ws=opening=null;if(w){w.onclose=w.onmessage=null;try{w.close()}catch(e){}}for(const p of wait.values())p.no(new Bad('연결이 끊겼어요'));wait.clear()};
const open=()=>ws?.readyState===1?Promise.resolve(ws):opening||=new Promise((ok,no)=>{const w=new WebSocket(URL_),t=setTimeout(()=>{w.onopen=w.onclose=null;w.close();opening=null;no(new Bad('바이낸스에 연결이 안 돼요'))},8000);
w.onopen=()=>{clearTimeout(t);ws=w;opening=null;ok(w)};w.onclose=()=>{clearTimeout(t);if(ws===w)drop();else{opening=null;no(new Bad('바이낸스에 연결이 안 돼요'))}};w.onmessage=e=>{let j;try{j=JSON.parse(e.data)}catch(x){return}const p=wait.get(j.id);if(p){wait.delete(j.id);p.ok(j)}}});
async function ask(k){for(let turn=0;;turn++){const w=await open(),q={apiKey:k.key,recvWindow:6000,timestamp:Math.round(H.now()+off)};q.signature=Array.from(await sign(k.secret,Object.keys(q).sort().map(x=>x+'='+q[x]).join('&')),x=>x.toString(16).padStart(2,'0')).join('');
const j=await new Promise((ok,no)=>{const id='p'+(++n),t=setTimeout(()=>{wait.delete(id);if(ws===w)drop();no(new Bad('바이낸스 답이 늦어요'))},7000);wait.set(id,{ok:v=>{clearTimeout(t);ok(v)},no:e=>{clearTimeout(t);no(e)}});try{w.send(JSON.stringify({id,method:ASK,params:q}))}catch(e){wait.delete(id);clearTimeout(t);no(new Bad('연결이 끊겼어요'))}});
if(j.status===200&&Array.isArray(j.result))return tidy(j.result);
if(j.error?.code===-1021&&!turn){const a=Date.now(),r=await(await fetch('https://fapi.binance.com/fapi/v1/time',{cache:'no-store'})).json();const v=r.serverTime-(a+Date.now())/2-(H.now()-Date.now());if(Number.isFinite(v)){off=v;continue}}throw WHY(j)}}
/* 들고 있는 것만: 종목, 수량(롱 +, 숏 -), 평단, 지금 손익, 증거금 */
const tidy=r=>big(r.filter(p=>+p.positionAmt&&+p.entryPrice>0&&/^[A-Z0-9_]{3,30}$/.test(p.symbol)).map(p=>({s:p.symbol.replace(/USDT$/,''),a:+p.positionAmt*(p.positionSide==='SHORT'&&+p.positionAmt>0?-1:1),e:+p.entryPrice,u:num(p.unRealizedProfit??p.unrealizedProfit),m:num(p.positionInitialMargin)||num(p.initialMargin)})));
async function loop(k){clearTimeout(timer);const id=++run;if(!K||!H.main)return;if(!H.awake()){drop();timer=setTimeout(loop,1000);return}
asking=id;hot=k===1;again=0;
try{const l=await ask(K);if(id!==run||!K)return;fail=0;put(l,'')}catch(e){if(id!==run||!K)return;fail++;if(e.stop){drop();put(null,e.message);return}if(fail>2)put(null,e instanceof Bad?e.message:'포지션을 못 읽었어요. 인터넷을 확인해 주세요')}
asking=0;timer=setTimeout(loop,fail?Math.min(60000,3000*2**fail):again?60:EVERY);again=0}
/* 지금 바로 다시 물어봄(2027-01-02). 주문 쪽(trade.js)이 체결이나 정리를 알아챘을 때 부름: 3초를 기다리지 않고 차트의 평단 줄이 바로 바뀌게.
   평소 차례로 묻던 중이었으면 그 답은 체결 전 것일 수 있어서 버리고(run이 바뀌어 loop가 무시함) 새로 물어봄. 이미 바로 읽기로 묻는 중이면 그 답이 온 뒤 한 번만 더.
   읽기만 하는 요청. 10초에 12번까지만(그 뒤는 평소처럼 3초마다), 요청이 실패하고 있을 때와 화면을 안 볼 때는 안 함 */
function kick(){if(!K||!H.main||fail||!H.awake())return;const t=Date.now();kt=kt.filter(v=>t-v<10000);if(kt.length>=12)return;kt.push(t);if(hot&&asking&&asking===run){again=1;return}loop(1)}
return{kick,begin(k){K=k;fail=0;loop()},stop(){K=null;run++;clearTimeout(timer);drop()},async test(k){try{return await ask(k)}catch(e){if(!K)drop();throw e}}}}

/* ---- OKX: 한 번 로그인해 두면 바뀔 때마다, 그리고 3초마다 알려 줌 */
function Okx(put){const URL_='wss://ws.okx.com/ws/v5/private',STOP=new Set(['60005','60007','60024','60032','50101','50105','50110','50111','50113','50119']);
const WHY=j=>{const c=String(j.code||''),m=String(j.msg||''),ip=(m.match(/(\d+\.\d+\.\d+\.\d+)/)||[])[1],s=STOP.has(c)||/whitelist|passphrase|apikey|api key|sign/i.test(m);
if(/50110/.test(c)||/whitelist/i.test(m))return new Bad('OKX 키의 IP 제한에 막혔어요'+(ip?'. 지금 이 기기는 '+ip:'')+'. OKX API 설정에서 IP 제한을 확인해 주세요',true);if(c==='60024'||c==='50105'||/passphrase/i.test(m))return new Bad('비밀번호(Passphrase)가 틀렸어요. 키를 만들 때 정한 비밀번호예요',true);if(c==='60007'||c==='50113'||/sign/i.test(m))return new Bad('시크릿 키가 틀렸어요. 다시 복사해 주세요',true);if(c==='50101')return new Bad('모의거래 키예요. 실제 거래 키로 만들어 주세요',true);if(s)return new Bad('OKX에 없는 API 키예요. 끝까지 다시 복사해 주세요',true);return new Bad('OKX가 연결을 거절했어요 ('+(c||m.slice(0,40))+')')};
let K=null,W=null,run=0,timer=0,fail=0,off=0;
/* 계약 1개가 실제로 몇 개인지. 종목마다 한 번만 받아 적어 둠 */
let CT={};try{CT=JSON.parse(localStorage.okct||'{}')||{}}catch(e){}
const pub=async p=>{const a=new AbortController,t=setTimeout(()=>a.abort(),7000);try{const j=await(await fetch('https://www.okx.com/api/v5/public/'+p,{signal:a.signal,cache:'no-store'})).json();if(j.code!=='0')throw Error(j.code);return j.data}finally{clearTimeout(t)}},
size=async i=>{if(CT[i]&&Date.now()-CT[i][1]<6048e5)return CT[i][0];try{const d=(await pub('instruments?instType=SWAP&instId='+i))[0],v=num(d?.ctVal)*(num(d?.ctMult)||1);if(v>0){CT[i]=[v,Date.now()];try{localStorage.okct=JSON.stringify(CT)}catch(e){}return v}}catch(e){}return CT[i]?.[0]||0},
tidy=async M=>big((await Promise.all([...M.values()].map(async p=>{const v=await size(p.instId),n=num(p.pos),q=v?Math.abs(n)*v:num(p.markPx)?num(p.notionalUsd)/num(p.markPx):0,d=p.posSide==='short'?-1:p.posSide==='long'?1:Math.sign(n),r=num(p.uplRatio),u=num(p.upl),b=p.instId.split('-');
return{s:(b[0]==='ANTHROPIC'?'ANT':b[0])+(b[1]==='USDT'?'':b[1]),a:+(q*d).toFixed(10),e:num(p.avgPx),u,m:r?Math.abs(u/r):num(p.margin)||num(p.imr),x:'o'}}))).filter(p=>p.a&&p.e>0));
/* 연결 하나. got(목록)은 새 소식이 올 때마다, bad(오류)는 끊기거나 거절당했을 때 한 번 */
function link(k,got,bad){const M=new Map();let w,buf=null,over=false,sub=0,seen=0,last=Date.now(),hb=0,q=0,turn=0;const end=e=>{if(over)return;over=true;clearInterval(hb);w.onclose=w.onmessage=w.onopen=null;try{w.close()}catch(x){}if(e)bad(e)},
tell=async()=>{const n=++q,l=await tidy(M);if(!over&&n===q)got(l)},login=async()=>{const t=String(Math.floor((H.now()+off)/1000)),s=btoa(String.fromCharCode(...await sign(k.secret,t+'GET/users/self/verify')));if(!over&&w.readyState===1)w.send(JSON.stringify({op:'login',args:[{apiKey:k.key,passphrase:k.pass,timestamp:t,sign:s}]}))};
try{w=new WebSocket(URL_)}catch(e){w={close(){}};setTimeout(()=>end(new Bad('OKX에 연결이 안 돼요')));return end}
const t0=Date.now();w.onopen=()=>login().catch(()=>end(new Bad('이 브라우저에서는 연결하지 못했어요')));w.onclose=()=>end(new Bad(sub?'연결이 끊겼어요':'OKX에 연결이 안 돼요'));
w.onmessage=e=>{last=Date.now();if(e.data==='pong'){if(sub&&!M.size)tell();return}let j;try{j=JSON.parse(e.data)}catch(x){return}
if(j.event==='login'){if(String(j.code)!=='0')return end(WHY(j));return w.send(JSON.stringify({op:'subscribe',args:[{channel:'positions',instType:'SWAP',extraParams:'{"updateInterval":"3000"}'}]}))}
if(j.event==='error'){if(/^(60004|60006|50102)$/.test(j.code)&&!turn++){return void pub('time').then(d=>{const v=num(d[0]?.ts)-H.now();if(num(d[0]?.ts)>0)off=v;end(new Bad('시계를 맞추고 다시 연결해요'))},()=>end(WHY(j)))}return end(WHY(j))}
if(j.event==='subscribe'){sub=Date.now();setTimeout(()=>{if(!over&&!seen)tell()},2000);return}
if(j.arg?.channel!=='positions'||!Array.isArray(j.data))return;const ok=j.data.filter(p=>/^[A-Z0-9]{1,24}-USD[TC]-SWAP$/.test(p.instId)),id=p=>p.posId||p.instId+p.posSide;seen=Date.now();
if(j.eventType==='snapshot'){if(!buf||!(j.curPage>1))buf=[];buf.push(...ok);if(j.lastPage===false)return;M.clear();for(const p of buf)if(num(p.pos))M.set(id(p),p);buf=null}else for(const p of ok)num(p.pos)?M.set(id(p),p):M.delete(id(p));tell()};
/* 살아 있는지 확인. 들고 있는 게 있는데 15초 넘게 소식이 없으면 새로 연결해서 다시 확인 */
hb=setInterval(()=>{const n=Date.now();if(!sub&&n-t0>9000||n-last>25000)return end(new Bad('OKX 답이 늦어요'));if(M.size&&n-seen>15000)return end(new Bad('다시 확인할게요'));if(w.readyState===1)w.send('ping')},8000);return end}
function go(){clearTimeout(timer);const id=++run;if(!K||!H.main)return;if(!H.awake()){W?.();W=null;timer=setTimeout(go,1000);return}
W?.();let good=0;W=link(K,l=>{if(id!==run||!K)return;good=1;fail=0;put(l,'')},e=>{if(id!==run||!K)return;W=null;if(e.stop){put(null,e.message);return}if(!good)fail++;if(fail>2)put(null,e.message);timer=setTimeout(go,fail?Math.min(60000,1500*2**fail):600)});nap(id)}
/* 화면을 안 볼 때는 끊음 */
const nap=id=>setTimeout(()=>{if(id!==run||!K)return;if(!H.awake()){run++;W?.();W=null;timer=setTimeout(go,1000)}else nap(id)},1000);
return{begin(k){K=k;fail=0;go()},stop(){K=null;run++;clearTimeout(timer);W?.();W=null},test:k=>new Promise((ok,no)=>{let turn=0;const f=()=>{const end=link(k,l=>{end();ok(l)},e=>/시계/.test(e.message)&&!turn++?f():no(e))};f()})}}

/* 키 보관 */
const db=(mode,fn)=>new Promise((ok,no)=>{const o=indexedDB.open('pos',1);o.onupgradeneeded=()=>o.result.createObjectStore('k');o.onerror=()=>no(o.error);o.onsuccess=()=>{const t=o.result.transaction('k',mode),r=fn(t.objectStore('k'));t.oncomplete=()=>{o.result.close();ok(r.result)};t.onerror=t.onabort=()=>{o.result.close();no(t.error)}}});
const EX={b:{n:'바이낸스',c:'#f0b90b',id:'key',api:Binance((l,e)=>H.set('b',l,e)),how:['바이낸스 <b>API 관리</b>에서 <b>시스템 생성</b> 키를 새로 만들어요','포지션만 볼 거면 <b>읽기</b>만 켜요. 앱에서 주문도 하려면 <b>선물 활성화</b>를 켜고 <b>IP 제한</b>에 집 와이파이 IP를 넣어요. <b>출금은 절대 켜지 마세요</b>','나온 키 두 개를 아래에 붙여 넣어요'],key:/^[A-Za-z0-9]{40,128}$/,sec:/^[A-Za-z0-9]{40,128}$/},
o:{n:'OKX',c:'#eef2f7',id:'okx',api:Okx((l,e)=>H.set('o',l,e)),how:['OKX <b>프로필 → API</b>에서 새 키를 만들어요','포지션만 볼 거면 <b>읽기</b>만 켜요. 앱에서 주문도 하려면 <b>거래</b>를 켜고 <b>IP 제한</b>에 집 와이파이 IP를 넣어요. <b>출금은 절대 켜지 마세요</b>','나온 키 두 개와, 만들 때 정한 <b>비밀번호(Passphrase)</b>를 넣어요'],key:/^[A-Za-z0-9-]{20,80}$/,sec:/^[A-Za-z0-9]{16,128}$/,pass:1}},
KS={b:'poson',o:'posono'},has={b:null,o:null};
const begin=(x,k)=>{has[x]=k;setTimeout(()=>window.TR?.keys(),0);try{localStorage[KS[x]]='1'}catch(e){}EX[x].api.begin(k)},
end=x=>{has[x]=null;EX[x].api.stop();try{localStorage.removeItem(KS[x])}catch(e){}H.set(x,[],'');return db('readwrite',s=>s.delete(EX[x].id)).catch(()=>{}).then(()=>window.TR?.keys())},
/* 저장해 둔 키를 읽어 시작. 다른 칸이나 다른 탭에서 끊었으면 여기서도 바로 멈춤 */
sync=async(...a)=>{for(const x of a.length?a:['b','o']){if(!H.on(x)){has[x]=null;EX[x].api.stop();continue}try{const k=await db('readonly',s=>s.get(EX[x].id));if(k&&H.on(x)){if(has[x]?.key!==k.key)begin(x,k)}else if(!k){try{localStorage.removeItem(KS[x])}catch(e){}H.set(x,[],'')}}catch(e){}}};
/* 창: 처음에는 거래소 고르기, 누르면 그 거래소 연결 */
function sheet(x){document.getElementById('psd')?.remove();const d=document.createElement('div');d.id='psd';d.setAttribute('role','dialog');d.setAttribute('aria-label','포지션 보기');const X=EX[x],on=X&&!!has[x],/* 연결돼 있으면 숨기기만 바로 */hide=!x&&(has.b||has.o)&&!['b','o'].some(i=>has[i]&&H.err(i)),inp=(i,t,p)=>`<label for="${i}">${t}</label><input id="${i}"${p?' type="password"':''} autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false">`;
d.innerHTML='<div>'+(hide?`<h3>포지션</h3><button class="hd" data-x="line">${H.line()?'포지션 숨기기':'포지션 보이기'}</button>${H.setTrade&&H.main&&!/[?&]slot=/.test(location.search)?`<button class="hd tr" data-x="trade">${H.trade()?'주문 버튼 끄기':'주문 버튼 켜기'}</button>`:''}<div class="r"><button data-x="no">닫기</button><button data-x="man">거래소 연결</button></div>`:!X?`<h3>내 포지션 보기</h3><p>연결하면 들고 있는 종목의 평단과 손익이 차트에 선으로 떠요. 둘 다 연결해도 돼요.</p>${['b','o'].map(i=>`<button class="ex" data-ex="${i}"><i style="background:${EX[i].c}"></i><b>${EX[i].n}</b><span class="${has[i]?H.err(i)?'bad':'ok':''}">${has[i]?H.err(i)?'확인 필요':'연결됨':'연결하기'}</span></button>`).join('')}<div class="r"><button data-x="no">닫기</button></div>`
:`<h3>${X.n} 연결</h3>${on?`<p>연결돼 있어요. 들고 있는 종목의 평단과 손익이 차트에 선으로 떠요.</p><p class="er" role="alert"></p><div class="r"><button data-x="back">뒤로</button><button data-x="del">연결 끊기</button></div>`:`<ol>${X.how.map(t=>`<li>${t}</li>`).join('')}</ol>${inp('p1','API 키')}${inp('p2','시크릿 키',1)}${X.pass?inp('p3','비밀번호 (Passphrase)',1):''}<p class="s">키는 이 기기에만 저장되고 ${X.n}로만 보내요. 이 앱에는 돈을 옮기는(출금) 기능이 없어요.</p><p class="er" role="alert"></p><div class="r"><button data-x="back">뒤로</button><button class="y" data-x="ok">연결</button></div>`}`)+'</div>';
const g=q=>d.querySelector(q),E=t=>{g('.er').textContent=t},shut=()=>{for(const i of d.querySelectorAll('input'))i.value='';d.remove()};if(on&&H.err(x))E(H.err(x));
d.addEventListener('click',async e=>{if(e.target===d)return shut();const b=e.target.closest('button');if(!b)return;if(b.dataset.ex){shut();return sheet(b.dataset.ex)}const v=b.dataset.x;if(v==='no')return shut();if(v==='line'){H.setLine(!H.line());return shut()}if(v==='trade'){H.setTrade(!H.trade());return shut()}if(v==='back'||v==='man'){shut();return sheet('m')}
if(v==='del'){if(!b.dataset.y){b.dataset.y=1;b.textContent='한 번 더 누르면 끊어요';return}await end(x);shut();return H.say(X.n+' 연결을 끊고 키를 지웠어요')}
const key=g('#p1').value.trim(),sec=g('#p2').value.trim(),pass=X.pass?g('#p3').value.trim():'';if(!X.key.test(key)||!X.sec.test(sec))return E('키가 비었거나 덜 복사됐어요. 키를 끝까지 붙여 넣어 주세요');if(key===sec)return E('두 칸에 같은 키를 넣었어요. 아래 칸에는 시크릿 키를 넣어 주세요');if(X.pass&&!pass)return E('키를 만들 때 정한 비밀번호(Passphrase)도 넣어 주세요');b.disabled=true;E('확인하는 중이에요');
try{const secret=await crypto.subtle.importKey('raw',new TextEncoder().encode(sec),{name:'HMAC',hash:'SHA-256'},false,['sign']),k=X.pass?{key,secret,pass}:{key,secret},l=await X.api.test(k);await db('readwrite',s=>s.put(k,X.id));navigator.storage?.persist?.().catch(()=>{});shut();begin(x,k);H.set(x,l,'');H.say(X.n+(l.length?` 연결됐어요. ${l.length}종목 들고 있어요`:' 연결됐어요. 지금은 들고 있는 게 없어요'))}catch(q){E(q instanceof Bad?q.message:'이 브라우저에서는 연결하지 못했어요')}finally{b.disabled=false}});
document.body.append(d)}
const ready=sync();window.POS={sync,open:()=>ready.then(()=>sync()).then(()=>sheet()),kick:x=>{try{EX[x]?.api.kick?.()}catch(e){}}};
})();
