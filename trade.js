/* 주문: 큰 차트 아래의 주문 버튼(시장가·틱 롱숏, 1·2·3개, 정리, 익절·손절 줄 끌기). 주문 버튼을 처음 켤 때만 불러와서 앱 켜는 속도에는 영향이 없음.
   - 키는 포지션 연결(pos.js)이 이 기기에 저장해 둔 것을 그대로 씀. 시크릿은 서명만 할 수 있고 다시 꺼내 볼 수 없는 모양이고, 그 거래소 말고는 아무 데도 보내지 않음
   - 보낸 주문은 절대 저절로 다시 보내지 않음. 답을 못 받으면 같은 주문 번호로 "들어갔는지"만 다시 물어봄
   - 출금, 이체 코드는 없음 */
(()=>{'use strict';
const PLAN=[1,1,2,2,2,2],TOTAL=10,TAG='qk',GAP=1000,LEVS=[1,2,3,5,10,20,25,50],H=window.POSH||{now:()=>Date.now()};
class Oops extends Error{constructor(m,code){super(m);this.code=code}}
class Unknown extends Error{}
const decs=s=>{s=String(+s<1e-6?(+s).toFixed(12):s);return s.includes('.')?s.replace(/0+$/,'').split('.')[1]?.length||0:0},
fit=(v,size,down)=>{const n=v/+size;return((down?Math.floor(n+1e-7):Math.round(n))*+size).toFixed(decs(size))},
cute=u=>{const r=Math.round(u*10)/10;return Number.isInteger(r)?String(r):r.toFixed(1)},
usd=v=>'$'+Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:0,maximumFractionDigits:Math.abs(v)<100?2:0}),
money=(v,tick)=>(+fit(v,tick)).toLocaleString('en-US',{minimumFractionDigits:decs(tick),maximumFractionDigits:decs(tick)}),
pm=v=>(v>=0?'+':'-')+'$'+Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:Math.abs(v)<1000?2:0,maximumFractionDigits:Math.abs(v)<1000?2:0}),
sleep=ms=>new Promise(r=>setTimeout(r,ms)),day=()=>new Date(Date.now()+324e5).toISOString().slice(0,10),
hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join(''),
newId=()=>TAG+hex(crypto.getRandomValues(new Uint8Array(10))),
hmac=(k,t)=>crypto.subtle.sign('HMAC',k,new TextEncoder().encode(t)),
get=async(url,ms=8000)=>{const c=new AbortController(),t=setTimeout(()=>c.abort(),ms);try{return await fetch(url,{signal:c.signal,cache:'no-store'})}finally{clearTimeout(t)}},
ls={get(k){try{return localStorage[k]||''}catch(e){return''}},set(k,v){try{if(v==='')localStorage.removeItem(k);else localStorage[k]=v}catch(e){}}};

/* ================= 바이낸스: 시세 규칙은 일반 요청, 계좌와 주문은 서명한 웹소켓(ws-fapi) ================= */
function Binance(K){
const MSG={'-1003':'바이낸스 요청이 너무 많아요. 1분 뒤에 다시 눌러 주세요','-1021':'기기 시간이 안 맞아요. 날짜와 시간 자동 설정을 켜 주세요','-1022':'시크릿 키가 틀렸어요. 포지션에서 다시 연결해 주세요','-2014':'API 키 모양이 틀렸어요. 포지션에서 다시 연결해 주세요','-2019':'증거금이 부족해요','-2021':'가격이 이미 그 자리를 지났어요. 다시 끌어 주세요','-4130':'이미 걸린 익절이나 손절이 있어요. 바이낸스 앱에서 지우고 다시 해 주세요','-2022':'정리할 물량이 없거나 이미 정리 주문이 걸려 있어요','-2027':'지금 레버리지로 들 수 있는 최대 물량을 넘어요','-2028':'바이낸스에 설정된 레버리지로는 증거금이 모자라요','-4164':'주문 금액이 바이낸스 최소 금액보다 작아요','-5022':'가격이 순간 움직여서 주문이 취소됐어요. 다시 눌러 주세요','-4061':'포지션 모드(단방향·양방향)가 안 맞아요. 다시 눌러 주세요'};
const Y=s=>s+'USDT';let off=0,n=0,ws=null,sock=null;const wait=new Map();
const open=()=>{if(ws)return ws;return ws=new Promise((ok,no)=>{const w=new WebSocket('wss://ws-fapi.binance.com/ws-fapi/v1');let up=false;
  const end=()=>{clearTimeout(t);if(sock===w||!up){ws=null;sock=null}for(const[id,p]of wait)if(p.w===w){wait.delete(id);p.no(new Unknown('끊김'))}no(new Oops('바이낸스 주문 서버에 연결이 안 돼요. 인터넷을 확인해 주세요','net'))},t=setTimeout(()=>{w.close();end()},7000);
  w.onopen=()=>{up=true;clearTimeout(t);sock=w;ok(w)};w.onclose=end;
  w.onmessage=e=>{let j;try{j=JSON.parse(e.data)}catch(x){return}const p=wait.get(j.id);if(p){wait.delete(j.id);p.ok(j)}}})},
drop=()=>{const w=sock;ws=null;sock=null;if(w){for(const[id,p]of wait)if(p.w===w){wait.delete(id);p.no(new Unknown('끊김'))}w.onclose=null;try{w.close()}catch(e){}}},
pub=async(path,q={})=>{const u=new URLSearchParams(q).toString();for(let turn=0;;turn++){try{const r=await get('https://fapi.binance.com'+path+(u?'?'+u:'')),j=await r.json();if(!r.ok){if(r.status===418||r.status===429)throw new Oops(MSG['-1003'],-1003);throw new Oops('바이낸스 시세를 못 받았어요 ('+(j.code||r.status)+')',j.code)}return j}catch(e){if(e instanceof Oops)throw e;if(turn)throw new Oops('바이낸스에 연결이 안 돼요. 인터넷을 확인해 주세요','net')}}},
sync=async()=>{const a=Date.now(),j=await pub('/fapi/v1/time');off=Math.round(j.serverTime-(a+Date.now())/2)},
/* read: 읽기만 하는 요청은 답이 없으면 한 번 더 물어봄. 주문은 절대 다시 안 보냄 */
call=async(method,p={})=>{const read=method==='order.status'||/^(v2\/)?account\./.test(method);
  for(let turn=0;;turn++){const q={...p,apiKey:K.key,recvWindow:5000},w=await open();q.timestamp=Date.now()+off;
    q.signature=hex(await hmac(K.secret,Object.keys(q).sort().map(k=>k+'='+q[k]).join('&')));let j;
    try{j=await new Promise((ok,no)=>{const id='q'+(++n);if(w.readyState!==1)return no(new Oops('연결이 끊겨서 주문을 안 보냈어요. 다시 눌러 주세요','closed'));
      const t=setTimeout(()=>{if(wait.delete(id))no(new Unknown('답 없음'));if(sock===w)drop()},7000);wait.set(id,{w,ok:v=>{clearTimeout(t);ok(v)},no:e=>{clearTimeout(t);no(e)}});w.send(JSON.stringify({id,method,params:q}))})}
    catch(e){if(e.code==='closed'&&turn===0){if(sock===w)drop();continue}if(!read||e instanceof Oops)throw e;if(turn===0)continue;throw new Oops('바이낸스 답이 없어요. 인터넷을 확인해 주세요','net')}
    if(j.status===200)return j.result;
    let code=j.error?.code;const text=String(j.error?.msg||'');if(code===-1021&&turn===0){await sync();continue}
    if(!read&&(code===-1007||j.status>=500&&/unknown|timeout/i.test(text)))throw new Unknown(text);
    if(j.status===418||j.status===429)code=-1003;
    if(code===-2015){const ip=(text.match(/request ip: ?([0-9a-f.:]+)/i)||[])[1];throw new Oops(read?'바이낸스가 키를 안 받아줬어요. 포지션에서 다시 연결해 주세요':'바이낸스 키에 선물 거래 권한이 없거나 IP가 안 맞아요. 바이낸스 API 관리에서 "선물 활성화"를 켜고 IP 제한을 확인해 주세요'+(ip?'. 지금 이 기기 IP는 '+ip:''),code)}
    throw new Oops(MSG[code]||'바이낸스가 거절했어요 ('+(code||j.status)+' '+text.slice(0,120)+')',code)}},
norm=o=>{const live=['NEW','PARTIALLY_FILLED'].includes(o.status),ps=o.positionSide||'BOTH',buy=o.side==='BUY',cut=ps==='BOTH'?o.reduceOnly===true||o.reduceOnly==='true':(ps==='LONG')!==buy;
  return{status:live?'live':o.status==='FILLED'?'filled':'dead',buy,cut,limit:o.type==='LIMIT',price:+o.price,avg:+o.avgPrice||0,left:Math.max(0,o.origQty-o.executedQty),filled:+o.executedQty||0}};
return{id:'b',ko:'바이낸스',drop,
  async rules(syms){const j=await pub('/fapi/v1/exchangeInfo'),out={},num=(...a)=>a.map(Number).find(x=>x>0&&isFinite(x))||0;
    for(const s of j.symbols){const y=s.symbol.replace(/USDT$/,'');if(s.status!=='TRADING'||!s.symbol.endsWith('USDT')||!syms.includes(y))continue;const f={};for(const x of s.filters||[])f[x.filterType]=x;const l=f.LOT_SIZE||{},m=f.MARKET_LOT_SIZE||{},q=f.MIN_NOTIONAL||f.NOTIONAL||{},st=+l.stepSize>0?l.stepSize:(10**-(s.quantityPrecision||0)).toFixed(s.quantityPrecision||0);
      if(!f.PRICE_FILTER)continue;out[y]={tick:f.PRICE_FILTER.tickSize,step:st,min:num(l.minQty,st),mstep:+m.stepSize>0?m.stepSize:st,mmax:num(m.maxQty,l.maxQty,1e12),low:num(q.notional,q.minNotional)}}return out},
  async wallet(){const b=(await call('v2/account.balance')).find(x=>x.asset==='USDT');return b?+b.balance:0},
  async look(s,r,cids){const[pos,...st]=await Promise.all([call('account.position',{symbol:Y(s)}),...cids.map(c=>call('order.status',{symbol:Y(s),origClientOrderId:c}).then(norm,e=>{if(e.code===-2013)return{status:'none'};throw e}))]);
    const me=pos.filter(p=>p.symbol===Y(s));if(!me.length)throw new Oops('바이낸스에서 포지션을 못 읽었어요. 잠시 뒤에 다시 해 볼게요');
    return{lev:+me[0].leverage||0,hedge:me.some(p=>p.positionSide!=='BOTH'),st,pos:me.filter(p=>+p.positionAmt).map(p=>{const a=+p.positionAmt;return{side:p.positionSide==='LONG'||p.positionSide==='BOTH'&&a>0?'long':'short',qty:Math.abs(a),entry:+p.entryPrice,pnl:+p.unRealizedProfit||0}})}},
  async place(s,r,o){const p={symbol:Y(s),side:o.buy?'BUY':'SELL',quantity:o.qty,newClientOrderId:o.cid,newOrderRespType:'RESULT'};if(o.hedge)p.positionSide=o.side.toUpperCase();else if(o.cut)p.reduceOnly='true';
    if(o.market)p.type='MARKET';else Object.assign(p,{type:'LIMIT',timeInForce:'GTX',priceMatch:'QUEUE'});return norm(await call('order.place',p))},
  async status(s,r,cid){try{return norm(await call('order.status',{symbol:Y(s),origClientOrderId:cid}))}catch(e){if(e.code===-2013)return{status:'none'};throw e}},
  async cancel(s,r,cid){try{await call('order.cancel',{symbol:Y(s),origClientOrderId:cid})}catch(e){if(e.code!==-2011)throw e}},
  /* 익절, 손절: 닿으면 시장가로 그 종목을 전부 정리하는 조건 주문. 앱이 꺼져 있어도 바이낸스가 처리함 */
  async algoPut(s,r,o){const q={algoType:'CONDITIONAL',symbol:Y(s),side:o.side==='long'?'SELL':'BUY',type:o.k==='tp'?'TAKE_PROFIT_MARKET':'STOP_MARKET',triggerPrice:o.price,closePosition:'true',workingType:'CONTRACT_PRICE',clientAlgoId:o.id};if(o.hedge)q.positionSide=o.side.toUpperCase();await call('algoOrder.place',q);return{}},
  async algoDrop(s,r,o){await call('algoOrder.cancel',{clientAlgoId:o.i})},
  algoLive:null,
  /* 바이낸스는 앱(브라우저)에서 레버리지를 바꾸는 요청을 받아주지 않음 */
  async setLev(){return'manual'}}}

/* ================= OKX: 주문과 취소는 로그인한 웹소켓, 익절·손절과 레버리지는 서명한 일반 요청 ================= */
function Okx(K){
const URL_='wss://ws.okx.com/ws/v5/private',API='https://www.okx.com',ID=s=>(s==='ANT'?'ANTHROPIC':s)+'-USDT-SWAP';
const WHY=(c,m,act)=>{c=String(c||'');m=String(m||'');const ip=(m.match(/(\d+\.\d+\.\d+\.\d+)/)||[])[1];
  if(c==='50110'||/whitelist/i.test(m))return new Oops('OKX 키의 IP 제한에 막혔어요'+(ip?'. 지금 이 기기는 '+ip:'')+'. OKX API 설정에서 IP를 확인해 주세요',c);
  if(c==='50120'||c==='50114'||/permission/i.test(m))return new Oops('OKX 키에 거래 권한이 없어요. OKX API 설정에서 "거래" 권한을 켜 주세요',c);
  if(c==='51008'||c==='51131'||/insufficient/i.test(m))return new Oops('증거금이 부족해요',c);if(c==='51020'||c==='51121')return new Oops('주문 수량이 OKX 최소 단위보다 작아요',c);if(c==='51004'||c==='51005'||c==='51006')return new Oops('지금 레버리지로 들 수 있는 최대 물량을 넘어요',c);
  if(c==='51001'||c==='51024'||c==='51028'||c==='51030')return new Oops('지금은 OKX에서 거래할 수 없는 종목이에요',c);if(c==='51169'||c==='51170'||c==='51022')return new Oops('정리할 물량이 없어요',c);if(c==='51280'||c==='51277'||c==='51278'||c==='51279')return new Oops('가격이 이미 그 자리를 지났어요. 다시 끌어 주세요',c);
  if(/^(60005|60007|60024|60032|50101|50105|50111|50113|50119)$/.test(c))return new Oops('OKX가 키를 안 받아줬어요. 포지션에서 다시 연결해 주세요',c);
  return new Oops('OKX가 '+(act||'요청')+'을 거절했어요 ('+c+' '+m.slice(0,110)+')',c)};
let w=null,ready=null,off=0,n=0,hb=0,last=0,acct=null,restBad=false,cfgAt=0;const wait=new Map(),P=new Map(),O=new Map(),CT={},LV={};
const hedgeGet=()=>ls.get('okhedge')==='1',td=(s)=>{for(const p of P.values())if(p.instId===ID(s)&&p.mgnMode)return p.mgnMode;return ls.get('oktd')||'cross'};
const b64=b=>btoa(String.fromCharCode(...new Uint8Array(b))),
kill=(why)=>{const x=w;w=null;ready=null;clearInterval(hb);if(x){x.onclose=x.onmessage=x.onopen=null;try{x.close()}catch(e){}}for(const[id,p]of wait){wait.delete(id);p.no(new Unknown(why||'끊김'))}},
conn=()=>ready||=new Promise((ok,no)=>{let x,done=false,turn=0;const fail=e=>{if(done)return;done=true;clearTimeout(t);if(w===x||!w)kill();else try{x.close()}catch(_){}ready=null;no(e)},t=setTimeout(()=>fail(new Oops('OKX 주문 서버에 연결이 안 돼요. 인터넷을 확인해 주세요','net')),9000);
  try{x=new WebSocket(URL_)}catch(e){return fail(new Oops('OKX 주문 서버에 연결이 안 돼요','net'))}w=x;acct=null;P.clear();P.at=0;O.clear();/* 끊긴 사이에 바뀐 주문은 모르므로 적어 둔 상태를 버리고 다시 물어봄 */
  const login=async()=>{const ts=String(Math.floor((H.now()+off)/1000));x.send(JSON.stringify({op:'login',args:[{apiKey:K.key,passphrase:K.pass,timestamp:ts,sign:b64(await hmac(K.secret,ts+'GET/users/self/verify'))}]}))};
  x.onopen=()=>login().catch(()=>fail(new Oops('이 브라우저에서는 연결하지 못했어요')));
  x.onclose=()=>{if(!done)return fail(new Oops('OKX 주문 서버에 연결이 안 돼요. 인터넷을 확인해 주세요','net'));if(w===x)kill()};
  x.onmessage=e=>{last=Date.now();if(e.data==='pong')return;let j;try{j=JSON.parse(e.data)}catch(_){return}
    if(j.event==='login'){if(String(j.code)!=='0')return fail(WHY(j.code,j.msg));x.send(JSON.stringify({op:'subscribe',args:[{channel:'account',ccy:'USDT'},{channel:'positions',instType:'SWAP'},{channel:'orders',instType:'SWAP'}]}));done=true;clearTimeout(t);hb=setInterval(()=>{if(w!==x)return;if(Date.now()-last>30000)return kill('답 없음');if(x.readyState===1)x.send('ping')},10000);return ok(x)}
    if(j.event==='error'){if(/^(60004|60006|50102)$/.test(j.code)&&!turn++)return void get(API+'/api/v5/public/time').then(r=>r.json()).then(d=>{const v=+d.data?.[0]?.ts;if(v>0)off=v-H.now();return login()}).catch(()=>fail(WHY(j.code,j.msg)));if(!done)return fail(WHY(j.code,j.msg));return}
    /* 들고 있는 게 없으면 OKX가 첫 소식을 안 보낼 수 있어서, 구독이 되고 1.5초 지나면 없는 것으로 봄 */if(j.event==='subscribe'){if(j.arg?.channel==='positions')setTimeout(()=>{if(w===x&&!P.at)P.at=Date.now()},1500);return}
    if(j.id&&wait.has(j.id)){const p=wait.get(j.id);wait.delete(j.id);return p.ok(j)}
    const ch=j.arg?.channel;if(!Array.isArray(j.data))return;
    if(ch==='account'){const d=(j.data[0]?.details||[]).find(v=>v.ccy==='USDT');acct={at:Date.now(),bal:d?+(d.cashBal||d.eq)||0:0}}
    else if(ch==='positions'){const id=p=>p.posId||p.instId+p.posSide;if(j.eventType==='snapshot'&&!(j.curPage>1))P.clear();for(const p of j.data)+p.pos?P.set(id(p),p):P.delete(id(p));P.at=Date.now()}
    else if(ch==='orders')for(const o of j.data)if(o.clOrdId)O.set(o.clOrdId,o)}}),
op=async(name,arg)=>{let x;try{x=await conn()}catch(e){throw e instanceof Oops?new Oops(e.message,'closed'):e}if(x.readyState!==1)throw new Oops('연결이 끊겨서 주문을 안 보냈어요. 다시 눌러 주세요','closed');
  const j=await new Promise((ok,no)=>{const id='t'+Date.now().toString(36)+(++n);const t=setTimeout(()=>{if(wait.delete(id))no(new Unknown('답 없음'))},7000);wait.set(id,{ok:v=>{clearTimeout(t);ok(v)},no:e=>{clearTimeout(t);no(e)}});x.send(JSON.stringify({id,op:name,args:[arg]}))});
  const d=j.data?.[0]||{};if(String(j.code)==='0'&&String(d.sCode||'0')==='0')return d;const c=String(d.sCode&&d.sCode!=='0'?d.sCode:j.code),m=d.sMsg||j.msg;
  if(/^(50001|50004|50013|50026)$/.test(c)||/timeout|busy|unavailable/i.test(m||''))throw new Unknown(m);const e=WHY(c,m,name==='order'?'주문':'취소');e.raw=m;throw e},
/* 서명한 일반 요청. OKX가 브라우저 요청을 막으면(CORS) restBad로 적어 두고 그 기능만 못 쓴다고 알려 줌 */
rest=async(method,path,body)=>{const ts=new Date(H.now()+off).toISOString(),b=body?JSON.stringify(body):'',c=new AbortController(),t=setTimeout(()=>c.abort(),8000);let r;
  try{r=await fetch(API+path,{method,signal:c.signal,cache:'no-store',headers:{'OK-ACCESS-KEY':K.key,'OK-ACCESS-SIGN':b64(await hmac(K.secret,ts+method+path+b)),'OK-ACCESS-TIMESTAMP':ts,'OK-ACCESS-PASSPHRASE':K.pass,'Content-Type':'application/json'},body:b||undefined})}
  catch(e){if(e.name==='AbortError')throw method==='GET'?new Oops('OKX 답이 없어요. 인터넷을 확인해 주세요','net'):new Unknown('답 없음');
    /* 공개 요청은 되는데 이것만 안 되면 OKX가 막은 것 */let pubOk=false;try{pubOk=(await get(API+'/api/v5/public/time',5000)).ok}catch(_){}if(pubOk){restBad=true;throw new Oops('blocked','blocked')}throw new Oops('OKX에 연결이 안 돼요. 인터넷을 확인해 주세요','net')}
  finally{clearTimeout(t)}
  let j;try{j=await r.json()}catch(e){throw method==='GET'?new Oops('OKX 답을 못 읽었어요','net'):new Unknown('답 깨짐')}restBad=false;
  const d=Array.isArray(j.data)?j.data:[];if(String(j.code)==='0'&&d.every(v=>!v.sCode||v.sCode==='0'))return d;const f=d.find(v=>v.sCode&&v.sCode!=='0');
  if(/^(50102|60006)$/.test(String(j.code))){try{const v=+(await(await get(API+'/api/v5/public/time')).json()).data?.[0]?.ts;if(v>0)off=v-H.now()}catch(_){}}
  const e=WHY(f?f.sCode:j.code,f?f.sMsg:j.msg);e.raw=f?f.sMsg:j.msg;throw e},
norm=o=>{const st=o.state,live=st==='live'||st==='partially_filled',buy=o.side==='buy',ps=o.posSide||'net',cut=ps==='net'?o.reduceOnly===true||o.reduceOnly==='true':(ps==='long')!==buy,ct=CT[o.instId]||0;
  return{status:live?'live':st==='filled'?'filled':'dead',buy,cut,limit:o.ordType!=='market',price:+o.px||0,avg:+o.avgPx||0,left:Math.max(0,o.sz-o.accFillSz)*ct,filled:(+o.accFillSz||0)*ct}},
cfg=async()=>{if(restBad||Date.now()-cfgAt<6e5)return;cfgAt=Date.now();try{const d=await rest('GET','/api/v5/account/config');if(d[0]?.posMode)ls.set('okhedge',d[0].posMode==='long_short_mode'?'1':'')}catch(e){}},
lev=async s=>{for(const p of P.values())if(p.instId===ID(s)&&+p.lever)return+p.lever;const c=LV[s];if(c&&Date.now()-c[1]<3e4)return c[0];if(restBad)return 0;LV[s]=[c?.[0]||0,Date.now()];try{const d=await rest('GET','/api/v5/account/leverage-info?instId='+ID(s)+'&mgnMode='+td(s));LV[s]=[+d[0]?.lever||0,Date.now()]}catch(e){}return LV[s][0]},
sz=(r,qty,down)=>fit(qty/r.ct,r.lot,down);
return{id:'o',ko:'OKX',drop(){kill()},
  async rules(syms,want){const d=(await(await get(API+'/api/v5/public/instruments?instType=SWAP&instId='+ID(want))).json()).data?.[0];if(!d||d.state!=='live')return{};const ct=(+d.ctVal||0)*(+d.ctMult||1);if(!(ct>0))return{};
    const dd=decs(d.lotSz)+decs(String(ct)),st=v=>String(+(v*ct).toFixed(dd));return{[want]:{tick:d.tickSz,step:st(+d.lotSz),min:+st(+d.minSz),mstep:st(+d.lotSz),mmax:+d.maxMktSz>0?d.maxMktSz*ct:1e12,low:0,ct,lot:d.lotSz}}},
  async wallet(){await conn();for(let i=0;i<25&&!acct;i++)await sleep(100);if(!acct&&!restBad)try{const d=(await rest('GET','/api/v5/account/balance?ccy=USDT'))[0]?.details?.find(v=>v.ccy==='USDT');if(d)acct={at:Date.now(),bal:+(d.cashBal||d.eq)||0}}catch(e){}if(!acct)throw new Oops('OKX에서 잔고를 못 읽었어요. 잠시 뒤에 다시 해 볼게요');return acct.bal},
  async look(s,r,cids){await conn();CT[ID(s)]=r.ct;for(let i=0;i<30&&!P.at;i++)await sleep(100);cfg();
    const me=[...P.values()].filter(p=>p.instId===ID(s)),st=await Promise.all(cids.map(async c=>{let o=O.get(c);if(!o&&!restBad)try{const d=await rest('GET','/api/v5/trade/order?instId='+ID(s)+'&clOrdId='+c);if(d[0])O.set(c,o=d[0])}catch(e){if(e.code==='51603')return{status:'none'}}return o?norm(o):{status:'?'}}));
    if(me.some(p=>p.posSide==='long'||p.posSide==='short'))ls.set('okhedge','1');else if(me.length)ls.set('okhedge','');
    return{lev:await lev(s),hedge:hedgeGet(),st,pos:me.map(p=>{const a=+p.pos;return{side:p.posSide==='long'||p.posSide==='net'&&a>0?'long':'short',qty:Math.abs(a)*r.ct,entry:+p.avgPx,pnl:+p.upl||0}})}},
  async place(s,r,o){CT[ID(s)]=r.ct;const a={instId:ID(s),tdMode:td(s),side:o.buy?'buy':'sell',sz:sz(r,+o.qty,o.cut),clOrdId:o.cid};if(!+a.sz)throw new Oops('주문 수량이 OKX 최소 단위보다 작아요');
    if(o.market)a.ordType='market';else{let t;try{t=(await(await get(API+'/api/v5/market/ticker?instId='+ID(s),4000)).json()).data?.[0]}catch(e){}const px=+(o.buy?t?.bidPx:t?.askPx);if(!(px>0))throw new Oops('OKX 호가를 못 받아서 주문을 안 보냈어요. 다시 눌러 주세요');a.ordType='post_only';a.px=fit(px,r.tick)}
    const mode=h=>{delete a.posSide;delete a.reduceOnly;if(h)a.posSide=o.side;else if(o.cut)a.reduceOnly=true};let h=o.hedge;mode(h);
    try{await op('order',a)}catch(e){/* 포지션 모드(단방향·양방향)를 잘못 알고 있었으면 확실히 거절된 주문이라 모드를 바꿔 한 번만 다시 보냄 */if(!(e instanceof Oops)||e.code!=='51000'||!/posSide/i.test(e.raw||''))throw e;h=!h;ls.set('okhedge',h?'1':'');mode(h);await op('order',a)}
    /* 체결 소식은 주문 채널로 옴. 잠깐 기다렸다가 그때까지의 상태를 돌려줌 */
    for(let i=0;i<(o.market?15:6);i++){const v=O.get(o.cid);if(v&&v.state!=='live'&&v.state!=='partially_filled')break;await sleep(100)}const v=O.get(o.cid);return v?norm(v):{status:'live',buy:o.buy,cut:o.cut,limit:!o.market,price:+a.px||0,avg:0,left:+o.qty,filled:0}},
  async status(s,r,cid){const o=O.get(cid);if(o)return norm(o);if(restBad)return{status:'?'};try{const d=await rest('GET','/api/v5/trade/order?instId='+ID(s)+'&clOrdId='+cid);if(d[0]){O.set(cid,d[0]);return norm(d[0])}}catch(e){if(e.code==='51603')return{status:'none'};if(e.code!=='blocked')throw e}return{status:'?'}},
  async cancel(s,r,cid){try{await op('cancel-order',{instId:ID(s),clOrdId:cid})}catch(e){if(e instanceof Unknown||e.code==='closed'||e.code==='net')throw e;if(!/^(51400|51401|51402|51410|51603)$/.test(e.code))throw e}},
  async algoPut(s,r,o){const tp=o.k==='tp',b={instId:ID(s),tdMode:td(s),side:o.side==='long'?'sell':'buy',ordType:'conditional',closeFraction:'1',cxlOnClosePos:true,algoClOrdId:o.id,[tp?'tpTriggerPx':'slTriggerPx']:o.price,[tp?'tpOrdPx':'slOrdPx']:'-1',[tp?'tpTriggerPxType':'slTriggerPxType']:'last'};if(o.hedge)b.posSide=o.side;else b.reduceOnly=true;
    try{const d=await rest('POST','/api/v5/trade/order-algo',b);return{a:d[0]?.algoId||''}}catch(e){if(e.code==='blocked')throw new Oops('OKX는 앱에서 익절·손절 거는 것을 막고 있어요. OKX 앱에서 걸어 주세요','blocked');throw e}},
  async algoDrop(s,r,o){if(!o.a)return;try{await rest('POST','/api/v5/trade/cancel-algos',[{instId:ID(s),algoId:o.a}])}catch(e){if(e.code==='blocked')throw new Oops('OKX는 앱에서 익절·손절 지우는 것을 막고 있어요. OKX 앱에서 지워 주세요','blocked');throw e}},
  /* 아직 걸려 있는 익절·손절 번호들. 못 물어보면 null(모름) */
  async algoLive(s){if(restBad)return null;try{const d=await rest('GET','/api/v5/trade/orders-algo-pending?ordType=conditional&instId='+ID(s));return new Set(d.map(v=>v.algoId))}catch(e){return null}},
  async setLev(s,v){try{await rest('POST','/api/v5/account/set-leverage',{instId:ID(s),lever:String(v),mgnMode:td(s)});LV[s]=[v,Date.now()];return'ok'}catch(e){if(e.code==='blocked')return'manual';throw e}}}}

/* 1·1·2·2·2·2: 다음에 탈 개수 */
const next=u=>{let a=0;for(const w of PLAN){a+=w;if(u<a-.5)return w}return 0};

/* ================= 주문 책상: 거래소와 상관없는 계산과 순서 ================= */
class Desk{
  constructor(ex){this.ex=ex;this.k='trd-'+ex.id;let d;try{d=JSON.parse(localStorage[this.k])}catch(e){}this.d={fixed:0,day:'',seed:0,rules:{},rulesAt:{},open:[],tps:{},levs:{},...d};this.fast=null;this.wal=null;this.algoAt=0;this.act={}}
  /* 익절·손절을 적어 두는 이름: 양방향 계정은 롱과 숏을 따로(종목:long, 종목:short) */
  keys(sym){return Object.keys(this.d.tps).filter(k=>k.split(':')[0]===sym)}
  save(){try{localStorage[this.k]=JSON.stringify(this.d)}catch(e){}ls.set('trtp',Object.keys(this.d.tps).length?'1':'')}
  lev(sym){const v=+this.d.levs[sym];return v>=1&&v<=125?v:5}
  async rule(sym){if(!this.d.rules[sym]||Date.now()-(this.d.rulesAt[sym]||0)>6048e5){const out=await this.ex.rules(TR.syms,sym);for(const k in out){this.d.rules[k]=out[k];this.d.rulesAt[k]=Date.now()}this.save()}
    if(!this.d.rules[sym])throw new Oops(this.ex.ko+'에서는 거래할 수 없는 종목이에요','nosym');return this.d.rules[sym]}
  /* px: 차트의 지금 가격. 물량 계산과 익절·손절 방향 확인에 씀 */
  async look(sym,px,fresh){const v=this.fast;if(v&&v.sym===sym&&!fresh&&Date.now()-v.at<1500){v.px=px||v.px;return v}
    const r=await this.rule(sym),mine=this.d.open.filter(o=>o.sym===sym);if(!this.wal||Date.now()-this.wal[0]>1e4)this.wal=[Date.now(),await this.ex.wallet()];
    const k=await this.ex.look(sym,r,mine.map(o=>o.cid)),st=k.st,dead=new Set(mine.filter((o,i)=>st[i].status==='filled'||st[i].status==='dead'||st[i].status==='none'&&Date.now()-o.at>6e4).map(o=>o.cid));if(dead.size){this.d.open=this.d.open.filter(o=>!dead.has(o.cid));this.save()}
    const held=k.pos,w=this.wal[1];if(this.d.fixed>0)this.d.seed=Math.min(this.d.fixed,w);else if(!(this.d.seed>0)||this.d.day!==day()&&!held.length){this.d.day=day();this.d.seed=w;this.save()}
    const L=this.lev(sym),unit=this.d.seed/TOTAL,U=x=>unit>0?x/L/unit:0,s={sym,at:Date.now(),r,px,lev:k.lev,L,hedge:k.hedge,both:held.length>1,seed:this.d.seed,wallet:w,unit,pos:null,ins:[],outs:[],unk:0,held:held.map(p=>({...p,u:U(p.qty*p.entry)})),insAll:[],outsAll:[]};
    for(const key of this.keys(sym)){const T=this.d.tps[key];if(T&&!held.some(p=>p.side===T.side)&&!this.wipe){this.wipe=1;try{for(const q of['tp','sl'])if(T[q])await this.drop1(key,q,true)}catch(e){}this.wipe=0}}
    /* 거래소 앱에서 지웠거나 이미 닿은 익절·손절은 여기서도 지움(물어볼 수 있는 거래소만) */
    if(this.keys(sym).length&&this.ex.algoLive&&Date.now()-this.algoAt>15000){this.algoAt=Date.now();const live=await this.ex.algoLive(sym);if(live){for(const key of this.keys(sym)){const t=this.d.tps[key];for(const q of['tp','sl'])if(t[q]?.a&&!live.has(t[q].a)&&Date.now()-(t[q].t||0)>5000)delete t[q];if(!t.tp&&!t.sl)delete this.d.tps[key]}this.save()}}
    mine.forEach((o,i)=>{const v=st[i];if(v.status==='?'||v.status==='none'&&!dead.has(o.cid)){s.unk++;return}if(v.status!=='live'||!v.limit)return;const side=(v.cut?!v.buy:v.buy)?'long':'short';(v.cut?s.outsAll:s.insAll).push({cid:o.cid,side,q:v.left,price:v.price,u:U(v.left*v.price)})});
    return this.fast=this.shape(s)}
  /* 롱과 숏을 같이 들고 있으면(양방향) 한쪽을 골라서 봄. side를 주면 그쪽으로 바꿈. 버튼, 정리, 익절·손절은 고른 쪽에만 */
  shape(s,side){const sym=s.sym,r=s.r,px=s.px,unit=s.unit,L=s.L;if(side)this.act[sym]=side;s.pos=s.held.find(p=>p.side===this.act[sym])||s.held[0]||null;
    const me=o=>!s.both||o.side===s.pos.side;s.ins=s.insAll.filter(me);s.outs=s.outsAll.filter(me);s.all=s.insAll.length+s.outsAll.length+s.unk;s.tk=s.hedge&&s.pos?sym+':'+s.pos.side:sym;s.tps=this.d.tps[s.tk]||{};
    /* 버튼이 할 일: 화면에 적힌 그대로만 주문함 */
    const sum=a=>a.reduce((t,o)=>t+o.u,0),dir=s.pos?s.pos.side:s.ins[0]?.side;s.dir=dir;s.wait=sum(s.ins);s.cut=sum(s.outs);const have=(s.pos?.u||0)+s.wait;
    const go=(side,n)=>{const ko=side==='long'?'롱':'숏';if(!(px>0)||!(unit>0))return{t:'-'};if(!dir||dir===side){if(have+n>TOTAL+.5)return{t:'초과'};const q=fit(unit*n*L/px,r.step);if(+q<r.min||q*px<r.low)return{t:'최소↓'};return{do:'in',side,n,q,t:ko}}
      if(!s.pos)return{t:'대기'};const left=s.pos.qty-s.outs.reduce((t,o)=>t+o.q,0),u=s.pos.u*left/s.pos.qty;if(left<+r.step/2)return{t:'대기'};const all=n>u-.5,end=(dir==='long'?'롱':'숏')+'정리';if(all&&n>u+.5)return{t:end};const q=fit(all?left:left*n/u,r.step,true);return+q>=r.min?{do:'out',side:dir,n,q,t:end}:{t:'최소↓'}};
    s.buy={1:go('long',1),2:go('long',2),3:go('long',3)};s.sell={1:go('short',1),2:go('short',2),3:go('short',3)};return s}
  async place(sym,r,side,cut,qty,market,hedge){const cid=newId(),buy=(side==='long')!==cut;let o=null;const forget=()=>{this.d.open=this.d.open.filter(x=>x.cid!==cid);this.save()};this.d.open.push({cid,sym,at:Date.now()});this.save(); // 보내기 전에 적어 둬서 앱이 꺼져도 안 잃어버림
    try{o=await this.ex.place(sym,r,{buy,qty,market,cut,side,hedge,cid})}
    catch(e){if(!(e instanceof Unknown)){forget();throw e}/* 들어갔는지 12초 안에서만 다시 물어봄 */const end=Date.now()+12000;for(const w of[300,700,1500,2500]){if(Date.now()+w>end)break;await sleep(w);try{o=await Promise.race([this.ex.status(sym,r,cid),sleep(Math.max(500,end-Date.now())).then(()=>null)]);if(o&&o.status!=='?'&&o.status!=='none')break;o=null}catch(x){}}if(!o)throw new Oops('주문이 들어갔는지 확인이 안 돼요. 다시 누르지 말고 '+this.ex.ko+' 앱에서 먼저 확인해 주세요')}
    finally{this.fast=null;this.wal=null}
    if(o.status!=='live')forget();if(o.status==='dead'&&!o.filled)throw new Oops('가격이 순간 움직여서 주문이 취소됐어요. 다시 눌러 주세요');return o}
  async drop1(key,k,quiet){const sym=key.split(':')[0],T=this.d.tps[key],o=T?.[k];if(!o)return;try{await this.ex.algoDrop(sym,this.d.rules[sym],o)}catch(e){if(e instanceof Unknown)throw new Oops('지워졌는지 확인이 안 돼요. '+this.ex.ko+' 앱에서 확인해 주세요');if(e.code===-1003||e.code==='closed'||e.code==='net'||e.code==='blocked'&&!quiet)throw e/* 그 밖은 이미 없는 주문 */}delete T[k];if(!T.tp&&!T.sl)delete this.d.tps[key];this.save()}
  async put1(sym,k,p,s){const i=newId(),keep=a=>{(this.d.tps[s.tk]||={side:s.pos.side}).side=s.pos.side;this.d.tps[s.tk][k]={i,p:+p,a:a||'',t:Date.now()};this.save()};
    try{keep((await this.ex.algoPut(sym,s.r,{k,price:p,side:s.pos.side,hedge:s.hedge,id:i})).a)}catch(e){if(e instanceof Unknown){keep('');throw new Oops('걸렸는지 확인이 안 돼요. '+this.ex.ko+' 앱에서 꼭 확인해 주세요')}throw e}}
  async guard(sym,k,v,px){const s=await this.look(sym,px,true),ko=k==='tp'?'익절':'손절';if(!s.pos)throw new Oops('들고 있는 물량이 없어요');const p=fit(v,s.r.tick),up=(s.pos.side==='long')===(k==='tp');if(up?+p<=px:+p>=px)throw new Oops('가격이 이미 그 자리를 지났어요. 다시 끌어 주세요');const old=s.tps[k]?.p;if(old)await this.drop1(s.tk,k);
    try{await this.put1(sym,k,p,s)}catch(e){if(old&&!/확인이 안/.test(e.message)){try{await this.put1(sym,k,fit(old,s.r.tick),s)}catch(x){throw new Oops(why(e,this.ex)+'. 지금 '+ko+'이 안 걸려 있어요!')}throw new Oops(why(e,this.ex)+'. 원래 '+ko+'은 그대로예요')}throw e}finally{this.fast=null}return ko+' '+money(+p,s.r.tick)+'에 걸었어요'}
  async cancel(sym){const m=this.d.open.filter(o=>o.sym===sym),r=await this.rule(sym);let n=0;for(const o of m){try{await this.ex.cancel(sym,r,o.cid);n++;this.d.open=this.d.open.filter(x=>x.cid!==o.cid);this.save()}catch(e){if(e instanceof Unknown)throw new Oops('취소됐는지 확인이 안 돼요. '+this.ex.ko+' 앱에서 확인해 주세요');throw e}}this.fast=null;return n}
  /* want: 화면에 보이던 버튼. 그사이 뜻이 바뀌었으면(진입이 정리로 등) 주문하지 않고 새로 보여 줌 */
  async tap(sym,k,n,want,mk,px){const s=await this.look(sym,px),b=s[k][n];if(!b.do||b.do!==want.do||b.side!==want.side)throw new Oops('방금 물량이 바뀌었어요. 버튼을 보고 다시 눌러 주세요');let q=b.q;
    if(mk){q=fit(Math.min(+q,s.r.mmax),s.r.mstep,b.do==='out');if(!+q||+q<s.r.min)throw new Oops('주문 수량이 최소 단위보다 작아요')}
    const o=await this.place(sym,s.r,b.side,b.do==='out',q,!!mk,s.hedge),p=o.avg||o.price;return`${mk?'시장가':'틱'} ${b.t} ${n}개${p?' '+money(p,s.r.tick):''}${o.status==='filled'?' 체결':' 걸었어요'}`}
  /* 반이나 전부를 맨 앞 호가에 걸어 정리. 체결될 때까지 기다림 */
  async out(sym,part,ko,px){const s=await this.look(sym,px);if(!s.pos)throw new Oops('들고 있는 물량이 없어요');if(s.outs.length)throw new Oops('정리 주문이 이미 걸려 있어요. 취소하고 다시 눌러 주세요');const q=fit(s.pos.qty*part,s.r.step,true);if(+q<s.r.min||!+q)throw new Oops('물량이 작아서 나눌 수 없어요');const o=await this.place(sym,s.r,s.pos.side,true,q,false,s.hedge),p=o.avg||o.price;return ko+(p?' '+money(p,s.r.tick):'')+(o.status==='filled'?' 체결':' 걸었어요')}
  async close(sym,px){await this.cancel(sym);const s=await this.look(sym,px,true);if(!s.pos)throw new Oops('들고 있는 물량이 없어요');let left=s.pos.qty;while(left>+s.r.mstep/2){const q=fit(Math.min(left,s.r.mmax),s.r.mstep);if(!+q)break;await this.place(sym,s.r,s.pos.side,true,q,true,s.hedge);left-=+q}try{for(const k of['tp','sl'])await this.drop1(s.tk,k,true)}catch(e){}return'시장가로 전부 정리했어요'}
  /* 레버리지: 앱의 물량 계산은 바로 바뀌고, 거래소 설정도 바꿀 수 있으면 같이 바꿈 */
  async setLev(sym,v,px){const s=await this.look(sym,px,true);if(s.pos||s.ins.length||s.outs.length||s.unk)throw new Oops('포지션이나 걸어 둔 주문이 있을 때는 못 바꿔요. 정리한 뒤에 바꿔 주세요');let how='manual';try{how=await this.ex.setLev(sym,v)}catch(e){throw new Oops(why(e,this.ex))}this.d.levs[sym]=v;this.save();this.fast=null;
    return how==='ok'?`${sym} 레버리지를 ${v}배로 바꿨어요`:`앱 물량은 ${v}배로 계산해요. ${this.ex.ko} 설정(${s.lev||'?'}배)은 앱에서 못 바꿔서, ${this.ex.ko} 앱에서 ${v}배로 맞춰 주세요`}
}
const why=(e,ex)=>e instanceof Oops?e.message:e instanceof Unknown?'확인이 안 돼요. '+(ex?.ko||'거래소')+' 앱을 확인해 주세요':'프로그램 오류예요. '+(ex?.ko||'거래소')+' 앱에서 주문을 확인해 주세요 ('+String(e?.message||e).slice(0,80)+')';

/* ================= 화면 ================= */
const box=document.getElementById('qk'),st=document.head.appendChild(document.createElement('style'));
st.textContent=`#qk{position:absolute;left:0;right:0;bottom:22px;z-index:2;padding:5px 10px 6px;background:#10171dd9;font-variant-numeric:tabular-nums}html:not(.pc) #qk{bottom:0;padding-bottom:3px}#qk button{border:0;font:inherit;color:inherit;touch-action:manipulation;cursor:pointer;min-height:0;min-width:0}#qk button:disabled{cursor:default}
#qk .a{display:flex;align-items:center;gap:6px;height:24px;padding:0 1px;font-size:13px;white-space:nowrap}#qk .a>span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;color:#c3cad8;text-shadow:0 0 4px #10171d,0 0 4px #10171d}#qk .a b{font-weight:600;color:#fff}#qk .a .up{color:var(--up)}#qk .a .dn{color:#ff6b80}#qk .a .sw{font-style:normal;font-size:11.5px;font-weight:700;margin-left:4px;padding:3px 7px;border-radius:9px;background:#ffffff26;color:#eef2f7;text-shadow:none}
#qk .c{flex:none;position:relative;height:22px;padding:0 8px;border-radius:11px;font-size:11.5px;font-weight:700;background:#ffffff1f;color:#eef2f7}#qk .c::after{content:'';position:absolute;inset:-7px -3px}#qk .c.x{background:#f6465d3d;color:#ffb3be}#qk .c.w{box-shadow:inset 0 0 0 1.5px #ffd35c;color:#ffd35c}
#qk .k{flex:none;display:flex;height:22px;border-radius:11px;background:#ffffff1a}#qk .k button{flex:none;white-space:nowrap;position:relative;height:22px;padding:0 9px;border-radius:11px;font-size:11.5px;font-weight:700;color:#aeb8c9}#qk .k button::after{content:'';position:absolute;inset:-7px 0}#qk .k .on{background:#eef2f7;color:#10171d}#qk .k .on[data-m='1']{background:#ff9f43;color:#1c1004}#qk.mk .g button:enabled{box-shadow:inset 0 0 0 1.5px #ff9f43}#qk.mk .g .n:enabled{box-shadow:inset 0 0 0 2.5px #ffd9ae}
#qk .s{display:flex;gap:3px;margin:3px 0 6px}#qk .s i{position:relative;overflow:hidden;height:5px;border-radius:3px;background:#ffffff2b}#qk .s u{position:absolute;inset:0;width:0}#qk .long u{background:#0ecb81}#qk .short u{background:#f6465d}#qk .s u.w{background:repeating-linear-gradient(115deg,#ffffffa0 0 3px,#ffffff30 3px 6px)}
#qk .g{display:grid;grid-template-columns:1fr 1fr;gap:10px}#qk .g>div{display:grid;grid-template-columns:1fr 1fr 1fr;gap:5px}
#qk .g button{position:relative;height:48px;padding:0;border-radius:11px;font-size:21px;font-weight:700;line-height:1;color:#fff;text-shadow:0 1px 2px #0006}#qk .by button{background:#0ecb81a6}#qk .sl button{background:#f6465da6}#qk .g .n{box-shadow:inset 0 0 0 2px #ffffffd0}#qk .g small{display:block;margin-top:4px;font-size:10.5px;font-weight:600;white-space:nowrap;letter-spacing:-.3px}#qk .g button:active:enabled{transform:scale(.95);filter:brightness(1.4)}#qk .g button:disabled{background:#ffffff14;color:#8c96a8;text-shadow:none}
#qk .e{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin-top:6px}#qk .e button{height:32px;padding:0;border-radius:10px;background:#ffffff1f;font-size:12.5px;font-weight:600;color:#eef2f7;white-space:nowrap}#qk .e [data-k=close]:enabled{color:#ff9dab}#qk .e button:disabled{background:#ffffff0f;color:#7c8698}#qk .e button:active:enabled{background:#ffffff3d}#qk .e .sure:enabled{background:#f6465de0;color:#fff}
#qk .z{display:flex;justify-content:space-between;gap:8px;height:20px;margin-top:4px;padding:0 3px;font-size:12px;line-height:20px;color:#aeb8c9;white-space:nowrap;overflow:hidden}#qk .z b{color:#fff;font-weight:650}#qk .z .wn{color:#ffd35c}
#qk .t{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(100% + 6px);width:max-content;max-width:calc(100% - 20px);padding:8px 14px;border-radius:16px;background:#26323ef2;color:#eef2f7;font-size:14px;line-height:1.4;pointer-events:none;white-space:normal}#qk .t.bad{background:#5a2431f5;color:#ffdfe4}.pc #qk{right:auto;width:min(460px,100%)}
#qkd{position:fixed;inset:0;z-index:20;overflow:auto;touch-action:pan-y;overscroll-behavior:contain;background:var(--bg);padding:18px 18px 30px}#qkd>div{max-width:440px;margin:auto}#qkd h3{margin:0 0 6px;font-size:20px}#qkd h4{margin:20px 0 8px;font-size:14px;color:var(--sub);font-weight:600}#qkd p,#qkd li{font-size:14.5px;line-height:1.55;color:#c3cad8;margin:0}#qkd ol,#qkd ul{margin:10px 0 12px;padding-left:20px}#qkd li{margin-bottom:5px}#qkd li b,#qkd p b{color:var(--ink)}
#qkd label{display:block;font-size:13.5px;color:var(--sub);margin:10px 0 4px}#qkd input{width:100%;height:46px;padding:0 12px;border:1px solid #3a4656;border-radius:10px;background:#19222b;color:var(--ink);font:16px/1 inherit;font-size:16px;-webkit-user-select:text;user-select:text}#qkd .r{display:flex;gap:8px;margin-top:12px}#qkd button{flex:1;height:48px;border:0;border-radius:12px;background:#26313d;color:var(--ink);font:inherit;font-size:16px;font-weight:600}#qkd .y{background:#0d9e66;color:#fff}#qkd .red{background:#c9364c;color:#fff}#qkd .del{color:#ff8c9c}#qkd .er{min-height:22px;margin-top:10px;color:#ff8c9c}#qkd button:disabled{opacity:.5}#qkd button[aria-pressed=true]{background:#eef2f7;color:#10171d}#qkd .lv{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}#qkd .lv button{flex:none}#qkd .ex i{display:block;font-style:normal;font-size:12px;font-weight:500;opacity:.75;margin-top:1px}#qkd .ex{line-height:1.15}`;
const pad=(k,t,c)=>`<div class="${c}">${[1,2,3].map(n=>`<button data-k="${k}" data-n="${n}" aria-label="${t} ${n}개">${n}<small></small></button>`).join('')}</div>`;
box.innerHTML='<div class="a"><button class="c ex" aria-label="거래소와 주문 설정"></button><button class="c lv" aria-label="레버리지"></button><span></span><div class="k" role="group" aria-label="주문 방법"><button data-m="">틱</button><button data-m="1">시장가</button></div></div><div class="s">'+PLAN.map(w=>`<i style="flex:${w}"><u></u><u class="w"></u></i>`).join('')+'</div><div class="g">'+pad('buy','롱','by')+pad('sell','숏','sl')+'</div><div class="e"><button data-k="cancel">주문 취소</button><button data-k="half">반 정리</button><button data-k="close">시장가 정리</button><button data-k="all">전부 정리</button></div><div class="z"></div><div class="t" role="status" hidden></div>';
const q=s=>box.querySelector(s),B=k=>q(`[data-k=${k}]`);let mk=false,desk=null,S=null,sym='',on=false,live=false,busy=false,timer=0,seq=0,sure=0,sureK='',hush=0,err='',cur=0,need='',keys={b:null,o:null},venue=ls.get('trex')==='o'?'o':'b';
const EXN={b:'바이낸스',o:'OKX'},say=(t,bad)=>{clearTimeout(hush);const e=q('.t');e.textContent=t;e.className='t'+(bad?' bad':'');e.hidden=!t;if(t)hush=setTimeout(()=>{e.hidden=true},bad?7000:2600)};
const gain=p=>(p-S.pos.entry)*S.pos.qty*(S.pos.side==='long'?1:-1);
function draw(){const s=S?.sym===sym?S:null,ok=s&&!busy&&!err&&Date.now()-s.at<6000&&cur>0,a=q('.a>span'),x=q('.ex'),l=q('.lv');x.textContent=EXN[venue];l.textContent=(s?s.L:desk?desk.lev(sym):5)+'x';l.disabled=!desk;l.className='c lv'+(s&&s.lev&&s.lev!==s.L?' w':'');
  if(need)a.textContent=need;else if(!s)a.textContent=err||'불러오는 중';else if(err)a.textContent=err;else if(s.pos){const p=s.pos,v=cur?gain(cur):p.pnl,c=v>=0?'up':'dn';a.innerHTML=`<b class="${p.side==='long'?'up':'dn'}">${p.side==='long'?'롱':'숏'} ${cute(p.u)}개</b> <b class="${c}">${pm(v)}</b>`+(s.both?` <i class="sw">⇄ ${p.side==='long'?'숏':'롱'} 보기</i>`:` · <b>${money(p.entry,s.r.tick)}</b>`)}
  else a.textContent=s.ins.length||s.unk?'주문 걸어 둠':'포지션 없음';
  q('.z').innerHTML=s&&!need?`<span>전체 시드 <b>${usd(s.seed)}</b></span><span>${s.lev&&s.lev!==s.L?`<span class="wn">${EXN[venue]} 설정 ${s.lev}배 · </span>`:''}1개 <b>${usd(s.unit)}</b> × ${s.L}배</span>`:'';
  let c=0;const u=s?.pos?.u||0,w=u+(s?.wait||0),n=s?next(w):0;q('.s').className='s '+(s?.dir||'');[...q('.s').children].forEach((e,i)=>{const k=PLAN[i],f=Math.max(0,Math.min(1,(u-c)/k)),g=Math.max(0,Math.min(1,(w-c)/k));e.children[0].style.width=(f>.93?1:f<.07?0:f)*100+'%';e.children[1].style.cssText=g-f>.07?`left:${f*100}%;width:${(g-f)*100}%`:'';c+=k});
  /* 흰 테두리: 1·1·2·2·2·2 순서로 다음에 탈 개수 */
  for(const b of box.querySelectorAll('.g button')){const k=b.dataset.k,m=+b.dataset.n,v=s?.[k][m];b.disabled=!ok||!v?.do;b.lastChild.textContent=(mk?'시장가 ':'틱 ')+(v?v.t:k==='buy'?'롱':'숏');b.className=v?.do==='in'&&m===n&&s.dir?'n':''}
  box.classList.toggle('mk',mk);for(const b of box.querySelectorAll('.k button')){const y=!!b.dataset.m===mk;b.className=y?'on':'';b.setAttribute('aria-pressed',y)}
  const wait=s?s.all:0;B('cancel').disabled=!ok||!wait;B('cancel').textContent=wait?`주문 취소 ${wait}`:'주문 취소';B('half').disabled=!ok||!s.pos||!!s.outs.length;const A=B('all'),ya=sure>Date.now()&&sureK==='all';A.disabled=B('half').disabled;A.className=ya?'sure':'';A.textContent=ya?'한 번 더!':'전부 정리';const z=B('close'),y=sure>Date.now()&&sureK==='close';z.disabled=!ok||!s.pos;z.className=y?'sure':'';z.textContent=y?'한 번 더!':'시장가 정리'}
async function load(){clearTimeout(timer);if(!on||!desk)return;const n=++seq,y=sym;if(!busy)try{const s=await desk.look(y,cur);if(n!==seq)return;S=s;err='';if(s.pos&&!s.tps.tp&&!s.tps.sl&&!ls.get('qktip2')){ls.set('qktip2','1');setTimeout(()=>{if(on&&S?.pos)say('평단 줄을 위아래로 끌면 익절·손절이 걸려요')},2900)}}catch(e){if(n!==seq)return;const m=why(e,desk.ex);if(m!==err&&on&&e.code!=='nosym')say(m,true);err=m;if(e.code==='nosym')S=null}draw();if(!S?.pos&&dr&&!busy)undrag();TR.paint();/* 걸어 둔 주문이 있으면 체결을 빨리 알아채게 더 자주 물어봄 */if(on)timer=setTimeout(load,err?4000:S&&(S.ins.length||S.outs.length||S.unk)?GAP/2:GAP)}
async function act(fn){if(busy||!desk)return;busy=true;seq++;clearTimeout(timer);draw();const d=desk;try{say(await fn())}catch(e){say(why(e,d.ex),true)}busy=false;await sleep(60);load()}
box.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.classList.contains('ex')){if(!busy)menu();return}if(b.classList.contains('lv')){if(!busy&&desk)levSheet();return}
  if('m'in b.dataset){if(!busy){mk=!!b.dataset.m;draw();if(mk)say('시장가: 누르면 바로 체결돼요')}return}const k=b.dataset.k;if(!k||busy||!desk||!S||S.sym!==sym||!(cur>0))return;const y=sym,was=sure>Date.now()?sureK:'',d=desk;sure=0;
  if(k==='buy'||k==='sell'){const n=+b.dataset.n,w=S[k][n];if(w.do)act(()=>d.tap(y,k,n,w,mk,cur))}else if(k==='cancel')act(async()=>{const n=await d.cancel(y);return n?`주문 ${n}개를 취소했어요`:'취소할 주문이 없어요'});else if(k==='half')act(()=>d.out(y,.5,'반 정리',cur));
  /* 전부 정리와 시장가 정리는 3초 안에 두 번 눌러야 나감 */else if(k==='all'||k==='close'){if(was===k)act(()=>k==='all'?d.out(y,1,'전부 정리',cur):d.close(y,cur));else{sure=Date.now()+3000;sureK=k;draw();setTimeout(draw,3050)}}});

/* ---- 차트 위: 걸어 둔 주문 줄, 익절·손절 줄, 평단 줄을 끌어 익절·손절 걸기 ---- */
const wrap=box.parentNode,lay=document.createElement('div');lay.id='qo';lay.innerHTML='<button class="p" data-d="tp" hidden><span></span><i data-c="tp" aria-label="익절 지우기">✕</i></button><button class="p" data-d="sl" hidden><span></span><i data-c="sl" aria-label="손절 지우기">✕</i></button><div class="c" hidden><p></p><small></small><div><button data-y="0">취소</button><button data-y="1">걸기</button></div></div>';wrap.append(lay);
st.textContent+=`#qo button{position:absolute;margin:0;border:0;font:600 12px/1 inherit;font-size:12px;white-space:nowrap;touch-action:none;cursor:ns-resize;min-height:0;min-width:0}#qo .p{left:0;top:0;height:26px;border-radius:8px;padding:0 9px;will-change:transform;z-index:2}#qo .p::after{content:'';position:absolute;inset:-9px -4px}#qo .p{display:flex;align-items:center;gap:7px;padding-right:4px;background:#10171dc8}#qo .p[hidden],#qo [hidden]{display:none}#qo .p i{position:relative;z-index:1;font-style:normal;display:grid;place-items:center;min-width:18px;height:18px;padding:0 3px;border-radius:5px;background:#ffffff1f;cursor:pointer}#qo .p i::after{content:'';position:absolute;inset:-10px -8px}#qo .up{color:#3fe0a0;box-shadow:inset 0 0 0 1px #0ecb81}#qo .dn{color:#ff8495;box-shadow:inset 0 0 0 1px #f6465d}
#qo .c{position:absolute;left:10px;right:10px;top:44px;z-index:5;max-width:420px;padding:14px;border-radius:18px;background:#1a232df5;box-shadow:0 6px 24px #000a}#qo .c p{margin:0;font-size:17px;font-weight:700;color:var(--ink)}#qo .c small{display:block;margin:3px 0 12px;font-size:13px;color:#aeb8c9}#qo .c>div{display:flex;gap:8px}#qo .c button{position:static;flex:1;height:46px;border-radius:12px;font-size:16px;font-weight:700;cursor:pointer;touch-action:manipulation;background:#2b3744;color:#eef2f7}#qo .c button[data-y="1"]{background:#0d9e66;color:#fff}#qo .c.l button[data-y="1"]{background:#d83c54}`;
const L=s=>lay.querySelector(s);let dr=null,G=null,askC='',askT=0;/* dr: 끌고 있거나 확인을 기다리는 가격 */
const undrag=()=>{dr=null;L('.c').hidden=true},kind=p=>Math.abs(p-cur)<S.r.tick*1.5?null:(p>cur)===(S.pos.side==='long')?'tp':'sl';
/* hot: 손이나 마우스가 닿은 줄(new=평단, tp, sl). 손은 뗀 뒤 3초 동안 */
let hot='',hotT=0;const isHot=k=>hot===k&&Date.now()<hotT;
function hud(x,g,r,c){G=g;if(c>0)cur=c;const s=on&&S?.sym===sym&&Date.now()-S.at<3e4?S:null;if(!s){for(const e of lay.querySelectorAll('.p'))e.hidden=true;return[]}
  const out=[],F='-apple-system,"Noto Sans CJK KR",sans-serif',line=(p,col,w)=>{const y=(Math.round(g.Y(p)*r)+.5)/r;if(y<0||y>g.ph)return false;x.strokeStyle=col;x.lineWidth=w||1;x.setLineDash([3,3]);x.beginPath();x.moveTo(0,y);x.lineTo(g.pw,y);x.stroke();x.setLineDash([]);return true},
  note=(t,p,col,dy)=>{const y0=g.Y(p),y=Math.max(11,Math.min(g.ph-11,y0)),b=y+(y0<20?9:dy||-8);x.font='600 11px '+F;x.textAlign='right';x.lineWidth=3;x.lineJoin='round';x.strokeStyle='#10171db0';x.strokeText(t,g.pw-34,b);x.fillStyle=col;x.fillText(t,g.pw-34,b);x.textAlign='left'};
  x.save();x.textBaseline='middle';
  /* 걸어 둔 주문: 얇은 점선과 작은 글씨 */
  for(const o of[...s.ins.map(o=>[o,0]),...s.outs.map(o=>[o,1])]){const[v,cut]=o,buy=(v.side==='long')!==!!cut,col=buy?'#0ecb81':'#f6465d';if(line(v.price,col+'90',1))note(`${cut?'정리':v.side==='long'?'롱':'숏'} ${cute(v.u)}개 대기`,v.price,buy?'#3fe0a0c8':'#ff8495c8');out.push([v.price,buy,0,'o'])}
  if(!s.pos){for(const e of lay.querySelectorAll('.p'))e.hidden=true;x.restore();return out}
  for(const k of['tp','sl']){const e=L(`.p[data-d=${k}]`),o=s.tps[k],h=isHot(k)||askC===k&&askT>Date.now();e.hidden=!o||dr?.k===k||!h;if(!o||dr?.k===k)continue;const v=gain(o.p),y0=g.Y(o.p),y=Math.max(11,Math.min(g.ph-11,y0)),up=k==='tp',t=(up?'익절 ':'손절 ')+pm(v);line(o.p,(up?'#0ecb81':'#f6465d')+(h?'':'70'),h?1.5:1);out.push([o.p,up,0,k]);
    if(h){e.className='p '+(up?'up':'dn');if(e.firstChild.textContent!==t)e.firstChild.textContent=t;e.lastChild.textContent=askC===k&&askT>Date.now()?'지우기':'✕';e.style.transform=`translate(${Math.max(6,g.pw-34)}px,${y-13}px) translateX(-100%)`}
    else note(t,o.p,up?'#3fe0a0b8':'#ff8495b8',y0>g.ph-20?-8:-8)}
  if(!dr&&isHot('new')){const hp=other&&s.held.find(p=>p.side===other)||s.pos,y=(Math.round(g.Y(hp.entry)*r)+.5)/r,t='↕ 끌어서 익절·손절';x.font='600 12px '+F;const w=x.measureText(t).width+14,l=Math.max(8,g.pw*.5-w/2),b=Math.max(12,Math.min(g.ph-12,y+(y>g.ph-40?-16:16)));x.fillStyle='#10171dd9';x.beginPath();x.roundRect?x.roundRect(l,b-10,w,20,6):x.rect(l,b-10,w,20);x.fill();x.fillStyle='#eef2f7';x.fillText(t,l+7,b+.5)}
  if(dr){const v=gain(dr.p),win=v>=0,a=g.Y(s.pos.entry),y=g.Y(dr.p),col=win?'#0ecb81':'#f6465d',t0=Math.max(0,Math.min(a,y));x.fillStyle=col+'24';x.fillRect(0,t0,g.pw,Math.max(0,Math.min(g.ph,Math.max(a,y))-t0));line(dr.p,col,1.5);const t=(win?'예상 이익 ':'예상 손실 ')+pm(v);x.font='700 13px '+F;x.textAlign='left';const w=x.measureText(t).width+16,b=Math.max(13,Math.min(g.ph-13,y+(y<a?-15:15)));x.fillStyle='#10171dd0';x.beginPath();x.roundRect?x.roundRect(8,b-12,w,24,7):x.rect(8,b-12,w,24);x.fill();x.fillStyle=win?'#3fe0a0':'#ff8495';x.fillText(t,16,b+.5);out.push([dr.p,win,1,'dr'])}
  x.restore();return out}
/* 줄 잡기: 차트(btc.html)의 손가락 동작이 부름. y는 차트 안의 세로 위치 */
let y0=0,p0=0,other='';const ready=()=>on&&!busy&&S?.sym===sym&&S.pos&&G&&cur>0,
ends=()=>{const c=L('.c'),k=dr&&kind(dr.p);if(!k){undrag();TR.paint();return say('위나 아래로 더 끌어 주세요')}dr.k=k;const v=gain(dr.p);c.className='c'+(k==='sl'?' l':'');L('.c p').textContent=`${k==='tp'?'익절':'손절'} ${money(dr.p,S.r.tick)} · 예상 ${pm(v)}`;L('.c small').textContent='이 가격에 닿으면 시장가로 전부 정리해요';c.hidden=false;TR.paint()},
grip={hit(y,tol){if(!ready())return'';let b='',m=tol;other='';for(const[k,p]of[['new',S.pos.entry],['tp',S.tps.tp?.p],['sl',S.tps.sl?.p],['dr',dr?.p]]){if(!p)continue;const d=Math.abs(G.Y(p)-y);if(d<m||d===m&&k==='dr'){m=d;b=k}}for(const p of S.held)if(p!==S.pos){const d=Math.abs(G.Y(p.entry)-y);if(d<m){m=d;b='new';other=p.side}}return b},
  hot(k,ms){const c=hot!==k||!isHot(k);if(k){hot=k;hotT=Date.now()+(ms||3000);if(ms!==1e9)setTimeout(()=>TR.paint(),(ms||3000)+30)}else{if(!hot)return;hot=''}if(c)TR.paint()},
  down(k,y){if(!ready())return false;if(k==='new'&&other&&S.both){const o=other;other='';swap(o)}p0=k==='new'?S.pos.entry:k==='dr'?dr?.p:S.tps[k]?.p;if(!p0)return false;y0=y-G.Y(p0);return true},
  move(y){if(!ready())return;const v=Math.max(2,Math.min(G.ph-2,y-y0));dr={p:+fit(G.P(v),S.r.tick)};dr.k=kind(dr.p);L('.c').hidden=true;TR.paint()},
  up(ok){hot='';if(ok&&dr&&S?.pos)ends();else{undrag();TR.paint()}}};
/* 떠 있는 이름표를 잡고 끌어도 됨 */
{let id=null,mv=false,s0=0;const Y=e=>e.clientY-wrap.getBoundingClientRect().top;
lay.addEventListener('pointerdown',e=>{const b=e.target.closest('[data-d]');if(!b||e.target.closest('[data-c]')||e.button>0||id!==null||!grip.down(b.dataset.d,Y(e)))return;id=e.pointerId;mv=false;s0=e.clientY;try{lay.setPointerCapture(id)}catch(x){}});
lay.addEventListener('pointermove',e=>{if(e.pointerId!==id||!mv&&Math.abs(e.clientY-s0)<5)return;mv=true;grip.move(Y(e))});
const up=e=>{if(e.pointerId!==id)return;id=null;if(mv)grip.up(e.type==='pointerup')};lay.addEventListener('pointerup',up);lay.addEventListener('pointercancel',up)}
lay.addEventListener('click',e=>{const y=sym,b=e.target.closest('[data-y]'),c=e.target.closest('[data-c]')?.dataset.c,d=desk,tk=S?.tk;if(!d||!tk)return;if(b&&dr&&!busy){const v=dr;undrag();TR.paint();if(b.dataset.y==='1')act(()=>d.guard(y,v.k,v.p,cur))}
  else if(c&&!busy){if(askC===c&&askT>Date.now()){askT=0;act(async()=>{await d.drop1(tk,c);d.fast=null;askC='';return(c==='tp'?'익절':'손절')+'을 지웠어요'})}else{askC=c;askT=Date.now()+3000;grip.hot(c);TR.paint();setTimeout(()=>TR.paint(),3050)}}});

/* 익절이나 손절로 정리된 뒤 남은 반대쪽 주문 지우기. 주문 버튼이 꺼져 있어도 앱이 켜져 있으면 확인함 */
setInterval(async()=>{const D=desk;if(!live||!D||busy||D.wipe)return;for(const key of Object.keys(D.d.tps)){const y=key.split(':')[0];if(on&&y===sym)continue;D.wipe=1;try{const r=await D.rule(y),k=await D.ex.look(y,r,[]);if(!k.pos.some(p=>p.side===D.d.tps[key]?.side))for(const q of['tp','sl'])await D.drop1(key,q,true)}catch(e){}D.wipe=0}if(!on&&!Object.keys(D.d.tps).length)D.ex.drop()},10000);

/* ---- 키: 포지션 연결이 저장해 둔 것을 읽어 옴 ---- */
const db=(mode,fn)=>new Promise((ok,no)=>{const o=indexedDB.open('pos',1);o.onupgradeneeded=()=>o.result.createObjectStore('k');o.onerror=()=>no(o.error);o.onsuccess=()=>{const t=o.result.transaction('k',mode),r=fn(t.objectStore('k'));t.oncomplete=()=>{o.result.close();ok(r.result)};t.onerror=t.onabort=()=>{o.result.close();no(t.error)}}});
const readKeys=async()=>{for(const[x,id]of[['b','key'],['o','okx']]){try{keys[x]=await db('readonly',s=>s.get(id))||null}catch(e){keys[x]=null}}};
/* 거래소 정하고 책상 차리기. 키가 바뀌었을 때만 새로 차림 */
let deskKey='';async function start(){await readKeys();if(!keys[venue]&&keys[venue==='b'?'o':'b']&&!ls.get('trex'))venue=venue==='b'?'o':'b';const k=keys[venue],id=k?venue+k.key:'';
  if(id!==deskKey){desk?.ex.drop();deskKey=id;desk=k?new Desk(venue==='b'?Binance(k):Okx(k)):null;S=null;err='';seq++;undrag()}if(!on)return;
  need=!k?EXN[venue]+' 연결이 필요해요. 여기를 눌러 주세요':!ls.get('trok')?'여기를 눌러 주문을 켜 주세요':'';if(need){S=null;clearTimeout(timer)}draw();TR.paint();if(!need)load()}
/* 롱과 숏을 같이 들고 있을 때: 윗줄을 누르면 보는 쪽이 바뀜 */
const swap=side=>{if(!desk||!S||S.sym!==sym||!S.both)return;desk.shape(S,side||(S.pos.side==='long'?'short':'long'));sure=0;undrag();draw();TR.paint()};
q('.a>span').addEventListener('click',()=>{if(busy)return;if(need)menu();else swap()});

/* ---- 창: 처음 켤 때 안내, 거래소와 시드, 레버리지 ---- */
function sheet(html,onclick){document.getElementById('qkd')?.remove();const d=document.createElement('div');d.id='qkd';d.setAttribute('role','dialog');d.innerHTML='<div>'+html+'</div>';const end=()=>{d.remove();draw()};d.addEventListener('click',e=>{const b=e.target.closest('button');if(b)onclick(b,d,end)});document.body.append(d);return d}
function menu(){readKeys().then(()=>{const k=keys[venue],agreed=!!ls.get('trok');
  if(k&&!agreed)return sheet(`<h3>진짜 주문이 나가요</h3><p>이 버튼들은 <b>${EXN[venue]} 선물에 실제 주문</b>을 넣어요. 연습 모드는 없어요.</p><ul><li>키에 <b>선물 거래 권한</b>이 켜져 있어야 해요. <b>출금 권한은 절대 켜지 마세요</b></li><li>키의 <b>IP 제한</b>에 집 와이파이 IP를 꼭 넣어 주세요</li><li>처음에는 <b>아주 작은 금액</b>으로 롱 1개 → 정리까지 해 보고 ${EXN[venue]} 앱과 맞는지 확인해 주세요</li><li>시장가 버튼은 누르는 즉시 체결돼요</li></ul><div class="r"><button data-x="no">닫기</button><button class="red" data-x="yes">알겠어요, 주문 켜기</button></div>`,(b,d,end)=>{if(b.dataset.x==='yes'){ls.set('trok','1');end();start();say('주문을 켰어요. 지금부터 진짜 주문이에요')}else end()});
  const fixed=desk?.d.fixed||'';sheet(`<h3>주문 설정</h3><h4>주문 넣을 거래소</h4><div class="r" style="margin-top:0">${['b','o'].map(x=>`<button class="ex" data-v="${x}" aria-pressed="${x===venue}">${EXN[x]}<i>${keys[x]?'연결됨':'연결 안 됨'}</i></button>`).join('')}</div>${k?`<label for="q3">시드 (달러). 비우면 선물 지갑 전체를 10칸으로 나눠요</label><input id="q3" inputmode="decimal" autocomplete="off" value="${fixed}"><p class="er" role="alert"></p><div class="r"><button data-x="no">닫기</button><button class="y" data-x="seed">저장</button></div>`:`<p style="margin-top:14px">${EXN[venue]}가 아직 연결돼 있지 않아요. 아래 버튼으로 키를 넣어 주세요. 주문하려면 키에 <b>선물 거래 권한</b>이 있어야 해요.</p><div class="r"><button data-x="no">닫기</button></div>`}<div class="r"><button data-x="keys">거래소 연결 관리</button><button class="del" data-x="off">주문 버튼 끄기</button></div>`,(b,d,end)=>{const x=b.dataset.x;
    if(b.dataset.v){if(b.dataset.v!==venue){venue=b.dataset.v;ls.set('trex',venue);start().then(menu)}return}
    if(x==='no')return end();if(x==='off'){end();return TR.off?.()}if(x==='keys'){end();return void document.getElementById('po')?.click()}
    if(x==='seed'){const t=d.querySelector('#q3').value.replace(/[$,\s]/g,''),v=Number(t||0);if(!(v>=0&&isFinite(v)))return void(d.querySelector('.er').textContent='시드는 숫자로 적어 주세요');desk.d.fixed=v;desk.d.day='';desk.d.seed=0;desk.fast=desk.wal=null;desk.save();end();say('시드를 저장했어요');load()}})})}
function levSheet(){const now=desk.lev(sym),ex=S?.sym===sym?S.lev:0;sheet(`<h3>${sym} 레버리지</h3><p>1개 = 시드의 1/10 × 레버리지예요. 지금 <b>${now}배</b>${ex?` · ${EXN[venue]} 설정 <b>${ex}배</b>`:''}</p><h4>배수 고르기</h4><div class="lv">${LEVS.map(v=>`<button data-l="${v}" aria-pressed="${v===now}">${v}x</button>`).join('')}</div><label for="q4">직접 입력 (1~125)</label><input id="q4" inputmode="numeric" autocomplete="off" value="${now}"><p class="er" role="alert"></p><div class="r"><button data-x="no">닫기</button><button class="y" data-x="ok">바꾸기</button></div>`,(b,d,end)=>{const i=d.querySelector('#q4');if(b.dataset.l){i.value=b.dataset.l;for(const e of d.querySelectorAll('[data-l]'))e.setAttribute('aria-pressed',e===b);return}if(b.dataset.x==='no')return end();
    const v=Number(i.value);if(!Number.isInteger(v)||v<1||v>125)return void(d.querySelector('.er').textContent='1부터 125 사이 숫자로 적어 주세요');const y=sym,D=desk;end();act(()=>D.setLev(y,v,cur))})}

const TR=window.TR={syms:[],paint(){},off:null,hud,grip,
set(o){const c=o.sym!==sym,w=on;sym=o.sym;on=o.on;live=o.live;if(c){S=null;err='';sure=0;seq++;say('');undrag();cur=0;if(desk)desk.fast=null}if(!on){clearTimeout(timer);seq++;if(w){undrag();TR.paint();if(!Object.keys(desk?.d.tps||{}).length||!live)desk?.ex.drop()}return}if(c||!w){draw();start()}},
/* 포지션 연결이 바뀌었을 때(새로 연결, 끊기) 부름 */
keys(){if(on)start();else deskKey='~'}};
draw();start();
})();
