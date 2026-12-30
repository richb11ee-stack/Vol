/* 단축키: 큰 차트 아래의 주문 버튼. 버튼을 처음 열 때만 불러와서 앱 켜는 속도에는 영향이 없음.
   키는 이 기기에만 저장하고(시크릿은 다시 꺼내 볼 수 없는 모양), 바이낸스 말고는 아무 데도 보내지 않음 */
(()=>{'use strict';
/* REAL_OK: 실제 주문 시험이 끝나기 전까지 false. false면 키를 받지도, 읽지도 않고 연습만 됨 */
const REAL_OK=false,PLAN=[1,1,2,2,2,2],TOTAL=10,LEV=5,TAG='qk',GAP=900;
const MSG={'-1003':'바이낸스 요청이 너무 많아요. 1분 뒤에 다시 눌러 주세요','-1021':'기기 시간이 안 맞아요. 날짜와 시간 자동 설정을 켜 주세요','-1022':'시크릿 키가 틀렸어요. 키를 다시 넣어 주세요','-2014':'API 키 모양이 틀렸어요. 키를 다시 넣어 주세요','-2019':'증거금이 부족해요','-2021':'가격이 이미 그 자리를 지났어요. 다시 끌어 주세요','-4130':'이미 걸린 익절이나 손절이 있어요. 바이낸스 앱에서 지우고 다시 해 주세요','-2022':'정리할 물량이 없거나 이미 정리 주문이 걸려 있어요','-2027':'지금 레버리지로 들 수 있는 최대 물량을 넘어요','-4164':'주문 금액이 바이낸스 최소 금액보다 작아요','-5022':'가격이 순간 움직여서 주문이 취소됐어요. 다시 눌러 주세요'};
class Oops extends Error{constructor(m,code){super(m);this.code=code}}
class Unknown extends Error{}
const decs=s=>{s=String(+s<1e-6?(+s).toFixed(10):s);return s.includes('.')?s.replace(/0+$/,'').split('.')[1].length:0},
fit=(v,size,down)=>{const n=v/+size;return((down?Math.floor(n+1e-7):Math.round(n))*+size).toFixed(decs(size))},
cute=u=>{const r=Math.round(u*10)/10;return Number.isInteger(r)?String(r):r.toFixed(1)},
usd=v=>'$'+Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:0,maximumFractionDigits:Math.abs(v)<100?2:0}),
money=(v,tick)=>(+fit(v,tick)).toLocaleString('en-US',{minimumFractionDigits:decs(tick),maximumFractionDigits:decs(tick)}),pm=v=>(v>=0?'+':'-')+'$'+Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:Math.abs(v)<1000?2:0,maximumFractionDigits:Math.abs(v)<1000?2:0}),
sleep=ms=>new Promise(r=>setTimeout(r,ms)),day=()=>new Date(Date.now()+324e5).toISOString().slice(0,10),
newId=()=>TAG+Array.from(crypto.getRandomValues(new Uint8Array(10)),b=>b.toString(16).padStart(2,'0')).join('');

/* 바이낸스 통신: 시세는 일반 요청, 계좌와 주문은 서명한 웹소켓 */
class Api{
  constructor(key,secret){this.key=key;this.secret=secret;this.off=0;this.wait=new Map();this.n=0;this.ws=null}
  async pub(path,q={}){const u=new URLSearchParams(q).toString();
    for(let turn=0;;turn++){const c=new AbortController(),t=setTimeout(()=>c.abort(),8000);
      try{const r=await fetch('https://fapi.binance.com'+path+(u?'?'+u:''),{signal:c.signal,cache:'no-store'}),j=await r.json();if(!r.ok){if(r.status===418||r.status===429)throw new Oops(MSG['-1003'],-1003);throw new Oops('시세를 못 받았어요 ('+(j.code||r.status)+')',j.code)}return j}
      catch(e){if(e instanceof Oops)throw e;if(turn)throw new Oops('바이낸스에 연결이 안 돼요. 인터넷을 확인해 주세요')}finally{clearTimeout(t)}}}
  open(){if(this.ws)return this.ws;return this.ws=new Promise((ok,no)=>{const w=new WebSocket('wss://ws-fapi.binance.com/ws-fapi/v1');let up=false;
    const end=()=>{clearTimeout(t);if(this.sock===w||!up){this.ws=null;this.sock=null}for(const[id,p]of this.wait)if(p.w===w){this.wait.delete(id);p.no(new Unknown('끊김'))}no(new Oops('바이낸스 주문 서버에 연결이 안 돼요. 인터넷을 확인해 주세요'))},t=setTimeout(()=>{w.close();end()},7000);
    w.onopen=()=>{up=true;clearTimeout(t);this.sock=w;ok(w)};w.onclose=end;
    w.onmessage=e=>{let j;try{j=JSON.parse(e.data)}catch(x){return}const p=this.wait.get(j.id);if(p){this.wait.delete(j.id);p.ok(j)}}})}
  drop(){const w=this.sock;this.ws=null;this.sock=null;if(w){for(const[id,p]of this.wait)if(p.w===w){this.wait.delete(id);p.no(new Unknown('끊김'))}w.onclose=null;w.close()}}
  async sync(){const a=Date.now(),j=await this.pub('/fapi/v1/time');this.off=Math.round(j.serverTime-(a+Date.now())/2)}
  async call(method,p={}){const read=method==='order.status'||/^(v2\/)?account\./.test(method);
    for(let turn=0;;turn++){const q={...p,apiKey:this.key,recvWindow:5000},w=await this.open();q.timestamp=Date.now()+this.off;
      const m=Object.keys(q).sort().map(k=>k+'='+q[k]).join('&'),sig=await crypto.subtle.sign('HMAC',this.secret,new TextEncoder().encode(m));q.signature=Array.from(new Uint8Array(sig),b=>b.toString(16).padStart(2,'0')).join('');let j;
      try{j=await new Promise((ok,no)=>{const id='q'+(++this.n);if(w.readyState!==1)return no(new Oops('연결이 끊겨서 주문을 안 보냈어요. 다시 눌러 주세요','closed'));
        const t=setTimeout(()=>{if(this.wait.delete(id))no(new Unknown('답 없음'));if(this.sock===w)this.drop()},7000);this.wait.set(id,{w,ok:v=>{clearTimeout(t);ok(v)},no:e=>{clearTimeout(t);no(e)}});w.send(JSON.stringify({id,method,params:q}))})}
      catch(e){if(e.code==='closed'&&turn===0){if(this.sock===w)this.drop();continue}if(!read||e instanceof Oops)throw e;if(turn===0)continue;throw new Oops('바이낸스 답이 없어요. 인터넷을 확인해 주세요')} // 보낸 주문은 절대 저절로 다시 안 보냄
      if(j.status===200)return j.result;
      let code=j.error?.code;const text=String(j.error?.msg||'');if(code===-1021&&turn===0){await this.sync();continue}
      if(!read&&(code===-1007||j.status>=500&&/unknown|timeout/i.test(text)))throw new Unknown(text);
      if(j.status===418||j.status===429)code=-1003;
      if(code===-2015){const ip=(text.match(/request ip: ?([0-9a-f.:]+)/i)||[])[1];throw new Oops('바이낸스가 막았어요. 선물 권한과 IP를 확인해 주세요'+(ip?'. 지금 이 기기 IP는 '+ip:''),code)}
      throw new Oops(MSG[code]||'바이낸스가 거절했어요 ('+(code||j.status)+' '+text.slice(0,120)+')',code)}}
}
/* 연습: 시세만 진짜이고 돈은 가짜. 바이낸스로 주문을 보내는 코드가 아예 없음 */
class Paper{
  constructor(){this.net=new Api();this.book={};try{this.d=JSON.parse(localStorage.qkpaper)}catch(e){}if(!this.d?.pos)this.d={bal:1000,pos:{},ord:[]};this.d.alg||=[]}
  drop(){}save(){try{localStorage.qkpaper=JSON.stringify(this.d)}catch(e){}}
  async pub(path,q){const j=await this.net.pub(path,q);if(path.endsWith('bookTicker')){this.book[q.symbol]=[+j.bidPrice,+j.askPrice];this.step(q.symbol)}return j}
  step(sym){const[b,a]=this.book[sym];for(const o of this.d.ord)if(o.symbol===sym&&o.status==='NEW'&&(o.side==='BUY'?a<=+o.price:b>=+o.price))this.fill(o,+o.price);for(const g of[...this.d.alg]){if(g.symbol!==sym)continue;const buy=g.side==='BUY',v=buy?a:b,t=+g.triggerPrice,tp=g.type[0]==='T';if((buy===tp)?v<=t:v>=t){this.d.alg=this.d.alg.filter(x=>x!==g);const x=this.d.pos[sym];if(x&&(x.a<0)===buy)this.fill({symbol:sym,side:g.side,origQty:String(Math.abs(x.a)),reduceOnly:true},v);this.save()}}}
  fill(o,p){const P=this.d.pos,x=P[o.symbol]||{a:0,e:0},one=+o.origQty*(o.side==='BUY'?1:-1);let n=one;if(o.reduceOnly){if(!x.a||Math.sign(n)===Math.sign(x.a)){o.status='EXPIRED';this.save();return}if(Math.abs(n)>Math.abs(x.a))n=-x.a}
    if(!x.a||Math.sign(n)===Math.sign(x.a)){x.e=(x.e*Math.abs(x.a)+p*Math.abs(n))/(Math.abs(x.a)+Math.abs(n))}else this.d.bal+=(p-x.e)*-n;x.a=+(x.a+n).toFixed(8);if(x.a)P[o.symbol]=x;else delete P[o.symbol];o.status='FILLED';o.updateTime=Date.now();o.executedQty=String(Math.abs(n));o.avgPrice=String(p);this.d.ord=this.d.ord.slice(-40);this.save()}
  async call(m,p){
    if(m==='v2/account.balance')return[{asset:'USDT',balance:String(this.d.bal)}];
    if(m==='account.position'){const x=this.d.pos[p.symbol],b=this.book[p.symbol];return[{symbol:p.symbol,positionSide:'BOTH',positionAmt:String(x?.a||0),entryPrice:String(x?.e||0),leverage:String(LEV),unRealizedProfit:String(x&&b?((b[0]+b[1])/2-x.e)*x.a:0)}]}
    const f=()=>{const o=this.d.ord.find(o=>o.clientOrderId===p.origClientOrderId);if(!o)throw new Oops('없는 주문',m==='order.cancel'?-2011:-2013);return o};
    if(m==='order.status')return{...f()};
    if(m==='order.cancel'){const o=f();if(o.status!=='NEW')throw new Oops('이미 끝난 주문',-2011);o.status='CANCELED';this.save();return{...o}}
    if(m==='algoOrder.place'){this.d.alg.push({...p});this.save();return{clientAlgoId:p.clientAlgoId,algoStatus:'NEW'}}
    if(m==='algoOrder.cancel'){const n=this.d.alg.length;this.d.alg=this.d.alg.filter(x=>x.clientAlgoId!==p.clientAlgoId);this.save();if(n===this.d.alg.length)throw new Oops('없는 주문',-2011);return{code:'200'}}
    if(m==='order.place'){const[b,a]=this.book[p.symbol],o={symbol:p.symbol,side:p.side,type:p.type,origQty:p.quantity,executedQty:'0',clientOrderId:p.newClientOrderId,positionSide:'BOTH',reduceOnly:p.reduceOnly==='true',status:'NEW',time:Date.now(),price:String(p.side==='BUY'?b:a)};this.d.ord.push(o);if(p.type==='MARKET')this.fill(o,p.side==='BUY'?a:b);this.save();return{...o}}
    throw new Oops('모르는 요청')}
}
/* 1·1·2·2·2·2: 다음에 탈 개수 */
const next=u=>{let a=0;for(const w of PLAN){a+=w;if(u<a-.5)return w}return 0};

class Desk{
  constructor(api,mode){this.api=api;this.mode=mode;this.k='qkdata-'+mode;let d;try{d=JSON.parse(localStorage[this.k])}catch(e){}this.d={fixed:0,day:'',seed:0,rules:{},rulesAt:0,open:[],fills:[],tps:{},...d};this.fast=null;this.wal=null}
  save(){try{localStorage[this.k]=JSON.stringify(this.d);localStorage.qktp=Object.keys(this.d.tps).length?'1':''}catch(e){}}
  async rule(sym){if(!this.d.rules[sym]||Date.now()-this.d.rulesAt>6048e5){const j=await this.api.pub('/fapi/v1/exchangeInfo'),out={},num=(...a)=>a.map(Number).find(x=>x>0&&isFinite(x))||0;
      for(const s of j.symbols){if(s.status!=='TRADING'||!QK.syms.includes(s.symbol))continue;const f={};for(const x of s.filters||[])f[x.filterType]=x;const l=f.LOT_SIZE||{},m=f.MARKET_LOT_SIZE||{},n=f.MIN_NOTIONAL||f.NOTIONAL||{},st=+l.stepSize>0?l.stepSize:(10**-(s.quantityPrecision||0)).toFixed(s.quantityPrecision||0);
        out[s.symbol]={tick:f.PRICE_FILTER.tickSize,step:st,min:num(l.minQty,st),mstep:+m.stepSize>0?m.stepSize:st,mmax:num(m.maxQty,l.maxQty,1e12),low:num(n.notional,n.minNotional)}}
      this.d.rules=out;this.d.rulesAt=Date.now();this.save()}
    if(!this.d.rules[sym])throw new Oops('지금은 거래할 수 없는 종목이에요');return this.d.rules[sym]}
  async look(sym,fresh){const v=this.fast;if(v&&v.sym===sym&&!fresh&&Date.now()-v.at<1500)return v;
    const r=await this.rule(sym),mine=this.d.open.filter(o=>o.sym===sym);if(!this.wal||Date.now()-this.wal[0]>1e4){const b=(await this.api.call('v2/account.balance')).find(x=>x.asset==='USDT');this.wal=[Date.now(),b?+b.balance:0]}
    const B=this.api.pub('/fapi/v1/ticker/bookTicker',{symbol:sym});if(this.mode!=='real')await B;/* 연습은 새 가격으로 체결시킨 다음에 읽음 */const[book,pos,...st]=await Promise.all([B,this.api.call('account.position',{symbol:sym}),...mine.map(o=>this.api.call('order.status',{symbol:sym,origClientOrderId:o.cid}).catch(e=>{if(e.code===-2013)return{status:Date.now()-o.at>6e4?'GONE':'?'};throw e}))]);
    mine.forEach((o,i)=>{if(st[i].status==='FILLED'||+st[i].executedQty>0&&!['NEW','PARTIALLY_FILLED'].includes(st[i].status))this.note(o.cid,sym,st[i])});const live=['NEW','PARTIALLY_FILLED'],dead=new Set(mine.filter((o,i)=>![...live,'?'].includes(st[i].status)).map(o=>o.cid));if(dead.size){this.d.open=this.d.open.filter(o=>!dead.has(o.cid));this.save()}
    const me=pos.filter(p=>p.symbol===sym),held=me.filter(p=>+p.positionAmt);if(!me.length||!(+me[0].leverage>0))throw new Oops('바이낸스에서 포지션을 못 읽었어요. 잠시 뒤에 다시 해 볼게요');
    const w=this.wal[1];if(this.d.fixed>0)this.d.seed=Math.min(this.d.fixed,w);else if(!(this.d.seed>0)||this.d.day!==day()&&!held.length){this.d.day=day();this.d.seed=w;this.save()}
    const unit=this.d.seed/TOTAL,U=x=>unit>0?x/LEV/unit:0,s={sym,at:Date.now(),r,bid:+book.bidPrice,ask:+book.askPrice,lev:+me[0].leverage,hedge:me.some(p=>p.positionSide!=='BOTH'),both:held.length>1,seed:this.d.seed,unit,pos:null,ins:[],outs:[]};
    if(held.length){const p=held[0],a=+p.positionAmt,side=p.positionSide==='LONG'||p.positionSide==='BOTH'&&a>0?'long':'short';s.pos={side,qty:Math.abs(a),entry:+p.entryPrice,pnl:+p.unRealizedProfit,u:U(Math.abs(a)*+p.entryPrice)}}
    const T=this.d.tps[sym];if(T&&(!s.pos||s.pos.side!==T.side)&&!this.wipe){this.wipe=1;try{for(const k of['tp','sl'])if(T[k])await this.drop1(sym,k)}catch(e){}this.wipe=0}s.tps=this.d.tps[sym]||{};
    for(const o of st){if(!live.includes(o.status)||o.type!=='LIMIT')continue;const buy=o.side==='BUY',ps=o.positionSide||'BOTH',cut=ps==='BOTH'?!!o.reduceOnly:(ps==='LONG')!==buy,side=(cut?!buy:buy)?'long':'short',q=o.origQty-o.executedQty;(cut?s.outs:s.ins).push({cid:o.clientOrderId,side,q,price:+o.price,u:U(q*o.price)})}
    /* 버튼이 할 일: 화면에 적힌 그대로만 주문함 */
    const sum=a=>a.reduce((t,o)=>t+o.u,0),dir=s.pos?s.pos.side:s.ins[0]?.side;s.dir=dir;s.wait=sum(s.ins);s.cut=sum(s.outs);const have=(s.pos?.u||0)+s.wait;
    const go=(side,n)=>{const ko=side==='long'?'롱':'숏';if(s.both)return{t:'불가'};if(!dir||dir===side){if(have+n>TOTAL+.5)return{t:'초과'};const q=fit(unit*n*LEV/(s.bid||1),r.step);if(+q<r.min||q*s.bid<r.low)return{t:'최소↓'};return{do:'in',side,n,q,t:ko}}
      if(!s.pos)return{t:'대기'};const left=s.pos.qty-s.outs.reduce((t,o)=>t+o.q,0),u=s.pos.u*left/s.pos.qty;if(left<+r.step/2)return{t:'대기'};const all=n>u-.5;const end=(dir==='long'?'롱':'숏')+'정리';if(all&&n>u+.5)return{t:end};const q=fit(all?left:left*n/u,r.step,true);return+q>=r.min?{do:'out',side:dir,n,q,t:end}:{t:'최소↓'}};
    s.buy={1:go('long',1),2:go('long',2)};s.sell={1:go('short',1),2:go('short',2)};return this.fast=s}
  /* 체결된 자리: 차트에 세모로 표시하려고 이 기기에 적어 둠 */
  note(cid,sym,o){if(this.d.fills.some(f=>f.i===cid))return;const p=+o.avgPrice||+o.price,q=+o.executedQty||0;if(!(p>0&&q>0))return;this.d.fills.push({i:cid,s:sym,t:+o.updateTime||Date.now(),p,q,b:o.side==='BUY'?1:0,u:this.d.seed>0?Math.round(q*p/LEV/this.d.seed*TOTAL*10)/10:0});this.d.fills=this.d.fills.slice(-80);this.save()}
  async place(sym,side,cut,qty,market,hedge){const cid=newId(),p={symbol:sym,side:(side==='long')!==cut?'BUY':'SELL',quantity:qty,newClientOrderId:cid,newOrderRespType:'RESULT'};if(hedge)p.positionSide=side.toUpperCase();else if(cut)p.reduceOnly='true';
    if(market)p.type='MARKET';else Object.assign(p,{type:'LIMIT',timeInForce:'GTX',priceMatch:'QUEUE'});
    let o=null;const forget=()=>{this.d.open=this.d.open.filter(x=>x.cid!==cid);this.save()};this.d.open.push({cid,sym,at:Date.now()});this.save(); // 보내기 전에 적어 둬서 앱이 꺼져도 안 잃어버림
    try{o=await this.api.call('order.place',p)}
    catch(e){if(!(e instanceof Unknown)){forget();throw e}for(const w of[300,700,1500,2500]){await sleep(w);try{o=await this.api.call('order.status',{symbol:sym,origClientOrderId:cid});break}catch(x){}}if(!o)throw new Oops('주문이 들어갔는지 확인이 안 돼요. 다시 누르지 말고 바이낸스 앱에서 먼저 확인해 주세요')}
    finally{this.fast=null;this.wal=null}
    if(!['NEW','PARTIALLY_FILLED'].includes(o.status)){this.note(cid,sym,o);forget()}if(['EXPIRED','CANCELED','REJECTED'].includes(o.status)&&!+o.executedQty)throw new Oops(MSG['-5022']);return o}
  /* 익절, 손절: 바이낸스에 걸어 두는 조건 주문. 닿으면 시장가로 전부 정리(물량을 더 타도 전부). 앱이 꺼져 있어도 바이낸스가 처리함 */
  async drop1(sym,k){const T=this.d.tps[sym],o=T?.[k];if(!o)return;try{await this.api.call('algoOrder.cancel',{clientAlgoId:o.i})}catch(e){if(e instanceof Unknown)throw new Oops('지워졌는지 확인이 안 돼요. 바이낸스 앱에서 확인해 주세요');if(e.code===-1003||!e.code||e.code==='closed')throw e/* 그 밖은 이미 없는 주문 */}delete T[k];if(!T.tp&&!T.sl)delete this.d.tps[sym];this.save()}
  async put1(sym,k,p,s){const i=newId(),q={algoType:'CONDITIONAL',symbol:sym,side:s.pos.side==='long'?'SELL':'BUY',type:k==='tp'?'TAKE_PROFIT_MARKET':'STOP_MARKET',triggerPrice:p,closePosition:'true',workingType:'CONTRACT_PRICE',clientAlgoId:i};if(s.hedge)q.positionSide=s.pos.side.toUpperCase();
    const keep=()=>{(this.d.tps[sym]||={side:s.pos.side}).side=s.pos.side;this.d.tps[sym][k]={i,p:+p};this.save()};try{await this.api.call('algoOrder.place',q);keep()}catch(e){if(e instanceof Unknown){keep();throw new Oops('걸렸는지 확인이 안 돼요. 바이낸스 앱에서 꼭 확인해 주세요')}throw e}}
  async guard(sym,k,v){const s=await this.look(sym,true),ko=k==='tp'?'익절':'손절';if(!s.pos)throw new Oops('들고 있는 물량이 없어요');const p=fit(v,s.r.tick),up=(s.pos.side==='long')===(k==='tp');if(up?+p<=s.ask:+p>=s.bid)throw new Oops(MSG['-2021']);const old=s.tps[k]?.p;if(old)await this.drop1(sym,k);
    try{await this.put1(sym,k,p,s)}catch(e){if(old&&!/확인이 안/.test(e.message)){try{await this.put1(sym,k,fit(old,s.r.tick),s)}catch(x){throw new Oops(why(e)+'. 지금 '+ko+'이 안 걸려 있어요!')}throw new Oops(why(e)+'. 원래 '+ko+'은 그대로예요')}throw e}finally{this.fast=null}return ko+' '+money(+p,s.r.tick)+'에 걸었어요'}
  async cancel(sym){const m=this.d.open.filter(o=>o.sym===sym);let n=0;for(const o of m){try{await this.api.call('order.cancel',{symbol:sym,origClientOrderId:o.cid});n++}catch(e){if(e instanceof Unknown)throw new Oops('취소됐는지 확인이 안 돼요. 바이낸스 앱에서 확인해 주세요');if(e.code!==-2011)throw e}}this.fast=null;return n}
  /* want: 화면에 보이던 버튼. 그사이 뜻이 바뀌었으면(진입이 정리로 등) 주문하지 않고 새로 보여 줌 */
  async tap(sym,k,n,want,mk){const s=await this.look(sym),b=s[k][n];if(!b.do||b.do!==want.do||b.side!==want.side)throw new Oops('방금 물량이 바뀌었어요. 버튼을 보고 다시 눌러 주세요');let q=b.q;if(mk){q=fit(Math.min(b.do==='in'?s.unit*n*LEV/(k==='buy'?s.ask:s.bid):+q,s.r.mmax),s.r.mstep,b.do==='out');if(!+q||+q<s.r.min)throw new Oops(MSG['-4164'])}const o=await this.place(sym,b.side,b.do==='out',q,!!mk,s.hedge);return`${mk?'시장가':k==='buy'?'틱매수':'틱매도'} ${mk?b.t+' ':''} ${n}개 ${(+fit(+o.avgPrice||+o.price,s.r.tick)).toLocaleString('en-US',{minimumFractionDigits:decs(s.r.tick)})}${o.status==='FILLED'?' 체결':' 걸었어요'}`}
  /* 반이나 전부를 맨 앞 호가에 걸어 정리. 체결될 때까지 기다림 */
  async out(sym,part,ko){const s=await this.look(sym);if(!s.pos)throw new Oops('들고 있는 물량이 없어요');if(s.outs.length)throw new Oops('정리 주문이 이미 걸려 있어요. 취소하고 다시 눌러 주세요');const q=fit(s.pos.qty*part,s.r.step,true);if(+q<s.r.min||!+q)throw new Oops('물량이 작아서 나눌 수 없어요');const o=await this.place(sym,s.pos.side,true,q,false,s.hedge);return ko+' '+money(+o.price||+o.avgPrice,s.r.tick)+(o.status==='FILLED'?' 체결':' 걸었어요')}
  async close(sym){await this.cancel(sym);const s=await this.look(sym,true);if(!s.pos)throw new Oops('들고 있는 물량이 없어요');let left=s.pos.qty;while(left>+s.r.mstep/2){const q=fit(Math.min(left,s.r.mmax),s.r.mstep);await this.place(sym,s.pos.side,true,q,true,s.hedge);left-=+q}try{for(const k of['tp','sl'])await this.drop1(sym,k)}catch(e){}return'시장가로 전부 정리했어요'}
}
const why=e=>e instanceof Oops?e.message:e instanceof Unknown?'확인이 안 돼요. 바이낸스 앱을 확인해 주세요':'프로그램 오류예요. 바이낸스 앱에서 주문을 확인해 주세요 ('+String(e?.message||e).slice(0,80)+')';

/* 화면 */
const box=document.getElementById('qk'),st=document.head.appendChild(document.createElement('style'));
st.textContent=`#qk{position:absolute;left:0;right:0;bottom:22px;z-index:2;padding:5px 10px 7px;background:#10171d9e;font-variant-numeric:tabular-nums}#qk button{border:0;font:inherit;color:inherit;touch-action:manipulation;cursor:pointer}#qk button:disabled{cursor:default}
#qk .a{display:flex;align-items:center;gap:8px;height:23px;padding:0 2px;font-size:13px;white-space:nowrap;text-shadow:0 0 4px #10171d,0 0 4px #10171d}#qk .a>span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;color:#c3cad8}#qk .a b{font-weight:600;color:#fff}#qk .a .up{color:var(--up)}#qk .a .dn{color:#ff6b80}
#qk .m{flex:none;position:relative;height:21px;min-height:0;min-width:0;padding:0 9px;border-radius:11px;font-size:11.5px;font-weight:700;background:#ffd35c2e;color:#ffd35c}#qk .m::after{content:'';position:absolute;inset:-6px -6px}#qk .m.real{background:#f6465d3d;color:#ff9dab}
#qk .k{flex:none;display:flex;height:22px;border-radius:11px;background:#ffffff1a}#qk .k button{flex:none;white-space:nowrap;position:relative;min-height:0;min-width:0;height:22px;padding:0 9px;border-radius:11px;font-size:11.5px;font-weight:700;color:#aeb8c9}#qk .k button::after{content:'';position:absolute;inset:-7px 0}#qk .k .on{background:#eef2f7;color:#10171d}#qk .k .on[data-m='1']{background:#ff9f43;color:#1c1004}#qk.mk .g button:enabled{box-shadow:inset 0 0 0 1.5px #ff9f43}#qk.mk .g .n:enabled{box-shadow:inset 0 0 0 2.5px #ffd9ae}
#qk .s{display:flex;gap:3px;margin:2px 0 6px}#qk .s i{position:relative;overflow:hidden;height:5px;border-radius:3px;background:#ffffff2b}#qk .s u{position:absolute;inset:0;width:0}#qk .long u{background:#0ecb81}#qk .short u{background:#f6465d}#qk .s u.w{background:repeating-linear-gradient(115deg,#ffffffa0 0 3px,#ffffff30 3px 6px)}
#qk .g{display:grid;grid-template-columns:1fr 1fr;gap:12px}#qk .g>div{display:grid;grid-template-columns:1fr 1fr;gap:6px}
#qk .g button{position:relative;height:48px;min-height:0;padding:0;border-radius:11px;font-size:22px;font-weight:700;line-height:1;color:#fff;text-shadow:0 1px 2px #0006}#qk .by button{background:#0ecb818c}#qk .sl button{background:#f6465d8c}#qk .g .n{box-shadow:inset 0 0 0 2px #ffffffd0}#qk .g small{display:block;margin-top:4px;font-size:11.5px;font-weight:600;white-space:nowrap}#qk .g button:active:enabled{transform:scale(.95);filter:brightness(1.4)}#qk .g button:disabled{background:#ffffff14;color:#8c96a8}#qk kbd{position:absolute;right:7px;top:6px;font-size:11px;line-height:1;font-family:inherit;font-weight:600;opacity:.7}html:not(.pc) #qk kbd{display:none}
#qk .e{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:6px}#qk .e button{height:32px;min-height:0;padding:0;border-radius:10px;background:#ffffff1f;font-size:12.5px;font-weight:600;color:#eef2f7;white-space:nowrap}#qk .e [data-k=close]:enabled{color:#ff9dab}#qk .e button:disabled{background:#ffffff0f;color:#7c8698}#qk .e button:active:enabled{background:#ffffff3d}#qk .e .sure:enabled{background:#f6465de0;color:#fff}
#qk .t{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(100% + 6px);width:max-content;max-width:calc(100% - 20px);padding:8px 14px;border-radius:16px;background:#26323ef2;color:#eef2f7;font-size:14px;line-height:1.4;pointer-events:none}#qk .t.bad{background:#5a2431f5;color:#ffdfe4}.pc #qk{right:auto;width:min(440px,100%)}
#qkd{position:fixed;inset:0;z-index:20;overflow:auto;touch-action:pan-y;overscroll-behavior:contain;background:var(--bg);padding:18px 18px 30px}#qkd>div{max-width:440px;margin:auto}#qkd h3{margin:0 0 4px;font-size:20px}#qkd p,#qkd li{font-size:14.5px;line-height:1.55;color:#c3cad8;margin:0}#qkd ol{margin:12px 0 14px;padding-left:20px}#qkd li{margin-bottom:5px}#qkd li b{color:var(--ink)}
#qkd label{display:block;font-size:13.5px;color:var(--sub);margin:10px 0 4px}#qkd input{width:100%;height:46px;padding:0 12px;border:1px solid #3a4656;border-radius:10px;background:#19222b;color:var(--ink);font:16px/1 inherit;font-size:16px;-webkit-user-select:text;user-select:text}#qkd .r{display:flex;gap:8px;margin-top:14px}#qkd button{flex:1;height:48px;border:0;border-radius:12px;background:#26313d;color:var(--ink);font:inherit;font-size:16px;font-weight:600}#qkd .y{background:#0d9e66;color:#fff}#qkd .del{color:#ff8c9c}#qkd .er{min-height:22px;margin-top:10px;color:#ff8c9c}#qkd button:disabled{opacity:.5}`;
const KEY={buy:{1:1,2:2},sell:{1:3,2:4}},pad=(k,t,c)=>`<div class="${c}">${[1,2].map(n=>`<button data-k="${k}" data-n="${n}" aria-label="${t} ${n}개">${n}<kbd>${KEY[k][n]}</kbd><small></small></button>`).join('')}</div>`;
box.innerHTML='<div class="a"><span></span><div class="k" role="group" aria-label="주문 방법"><button data-m="">틱</button><button data-m="1">시장가</button></div><button class="m"></button></div><div class="s">'+PLAN.map(w=>`<i style="flex:${w}"><u></u><u class="w"></u></i>`).join('')+'</div><div class="g">'+pad('buy','틱매수','by')+pad('sell','틱매도','sl')+'</div><div class="e"><button data-k="cancel">주문 취소</button><button data-k="half">반 덜기</button><button data-k="all">전부 정리</button><button data-k="close">시장가 정리</button></div><div class="t" role="status" hidden></div>';
const q=s=>box.querySelector(s),B=k=>q(`[data-k=${k}]`);let mk=false,desk=null,S=null,sym='',on=false,live=false,busy=false,timer=0,seq=0,sure=0,hush=0,err='';
const say=(t,bad)=>{clearTimeout(hush);const e=q('.t');e.textContent=t;e.className='t'+(bad?' bad':'');e.hidden=!t;if(t)hush=setTimeout(()=>{e.hidden=true},bad?6500:2600)};
function draw(){const real=desk?.mode==='real',m=q('.m');m.textContent=real?'실전':'연습';m.className='m'+(real?' real':'');m.setAttribute('aria-label',(real?'실전':'연습')+', 바이낸스 연결 설정');
  const s=S?.sym===sym?S:null,ok=s&&!busy&&!err&&Date.now()-s.at<6000,a=q('.a>span');
  if(!s)a.textContent=err||'불러오는 중';else if(err)a.textContent=err;else if(s.pos){const p=s.pos,v=cur?gain(cur):p.pnl,c=v>=0?'up':'dn';a.innerHTML=`<b class="${p.side==='long'?'up':'dn'}">${p.side==='long'?'롱':'숏'} ${cute(p.u)}개</b> <b class="${c}">${pm(v)}</b> · 평단 <b>${money(p.entry,s.r.tick)}</b>`}
  else a.innerHTML=`1개 <b>${usd(s.unit)}</b> × ${LEV}배 · 시드 ${usd(s.seed)}`;
  let c=0;const u=s?.pos?.u||0,w=u+(s?.wait||0),n=s?next(w):0;q('.s').className='s '+(s?.dir||'');[...q('.s').children].forEach((e,i)=>{const k=PLAN[i],f=Math.max(0,Math.min(1,(u-c)/k)),g=Math.max(0,Math.min(1,(w-c)/k));e.children[0].style.width=(f>.93?1:f<.07?0:f)*100+'%';e.children[1].style.cssText=g-f>.07?`left:${f*100}%;width:${(g-f)*100}%`:'';c+=k});
  /* 흰 테두리: 1·1·2·2·2·2 순서로 다음에 탈 개수 */
  for(const b of box.querySelectorAll('.g button')){const k=b.dataset.k,m=+b.dataset.n,v=s?.[k][m];b.disabled=!ok||!v?.do;b.lastChild.textContent=(mk?'시장가':k==='buy'?'틱매수':'틱매도')+(v?' '+v.t:'');b.className=v?.do==='in'&&m===n&&s.dir?'n':''}
  box.classList.toggle('mk',mk);for(const b of box.querySelectorAll('.k button')){const y=!!b.dataset.m===mk;b.className=y?'on':'';b.setAttribute('aria-pressed',y)}
  const wait=s?s.ins.length+s.outs.length:0;B('cancel').disabled=!ok||!wait;B('cancel').textContent=wait?`주문 취소 ${wait}`:'주문 취소';B('half').disabled=!ok||!s.pos||!!s.outs.length||s.both;B('all').disabled=B('half').disabled;const x=B('close'),y=sure>Date.now();x.disabled=!ok||!s.pos||s.both;x.className=y?'sure':'';x.textContent=y?'한 번 더!':'시장가 정리'}
async function load(){clearTimeout(timer);if(!on||!desk)return;const n=++seq,y=sym;if(!busy)try{const s=await desk.look(y);if(n!==seq)return;S=s;err='';if(s.pos&&!s.tps.tp&&!s.tps.sl)try{if(!localStorage.qktip2){localStorage.qktip2='1';setTimeout(()=>{if(on&&S?.pos)say('평단 줄을 위아래로 끌면 익절·손절이 걸려요')},2900)}}catch(e){}if(desk.mode==='real'&&s.lev!==LEV&&!desk.said?.[y]){(desk.said||={})[y]=1;say(`바이낸스 ${y.replace('USDT','')} 레버리지가 ${s.lev}배예요. 물량은 ${LEV}배 기준으로 계산해요`)}}catch(e){if(n!==seq)return;const m=why(e);if(m!==err&&on)say(m,true);err=m}draw();if(!S?.pos&&dr&&!busy)undrag();QK.paint();if(on)timer=setTimeout(load,err?4000:GAP)}
async function act(fn){if(busy)return;busy=true;seq++;clearTimeout(timer);draw();try{say(await fn())}catch(e){say(why(e),true)}busy=false;await sleep(60);load()}
box.addEventListener('click',e=>{const k=e.target.closest('button')?.dataset.k;if(e.target.closest('.m')){if(!busy)setup();return}const M=e.target.closest('[data-m]');if(M){if(!busy){mk=!!M.dataset.m;draw();if(mk)say('시장가: 누르면 바로 체결돼요')}return}if(!k||busy||!S||S.sym!==sym)return;const y=sym,was=sure;sure=0;
  if(k==='buy'||k==='sell'){const n=+e.target.closest('button').dataset.n,w=S[k][n];if(w.do)act(()=>desk.tap(y,k,n,w,mk))}else if(k==='cancel')act(async()=>{const n=await desk.cancel(y);return n?`주문 ${n}개를 취소했어요`:'취소할 주문이 없어요'});else if(k==='half')act(()=>desk.out(y,.5,'반 덜기'));else if(k==='all')act(()=>desk.out(y,1,'전부 정리'));
  else if(k==='close'){if(was>Date.now())act(()=>desk.close(y));else{sure=Date.now()+3000;draw();setTimeout(draw,3050)}}});

/* 평단 줄에서 위아래로 끌어 익절, 손절 걸기 */
const wrap=box.parentNode,lay=document.createElement('div');lay.id='qo';lay.innerHTML='<button class="p" data-d="tp" hidden><span></span><i data-c="tp" aria-label="익절 지우기">✕</i></button><button class="p" data-d="sl" hidden><span></span><i data-c="sl" aria-label="손절 지우기">✕</i></button><div class="c" hidden><p></p><small></small><div><button data-y="0">취소</button><button data-y="1">걸기</button></div></div>';wrap.append(lay);
st.textContent+=`#qo button{position:absolute;margin:0;border:0;font:600 12px/1 inherit;font-size:12px;white-space:nowrap;touch-action:none;cursor:ns-resize;min-height:0;min-width:0}#qo .p{left:0;top:0;height:26px;border-radius:8px;padding:0 9px;will-change:transform;z-index:2}#qo .p::after{content:'';position:absolute;inset:-9px -4px}#qo .p{display:flex;align-items:center;gap:7px;padding-right:4px;background:#10171dc8}#qo .p[hidden],#qo [hidden]{display:none}#qo .p i{position:relative;z-index:1;font-style:normal;display:grid;place-items:center;min-width:18px;height:18px;padding:0 3px;border-radius:5px;background:#ffffff1f;cursor:pointer}#qo .p i::after{content:'';position:absolute;inset:-10px -8px}#qo .up{color:#3fe0a0;box-shadow:inset 0 0 0 1px #0ecb81}#qo .dn{color:#ff8495;box-shadow:inset 0 0 0 1px #f6465d}
#qo .c{position:absolute;left:10px;right:10px;bottom:30px;z-index:5;max-width:420px;padding:14px;border-radius:18px;background:#1a232df5;box-shadow:0 6px 24px #000a}#qo .c p{margin:0;font-size:17px;font-weight:700;color:var(--ink)}#qo .c small{display:block;margin:3px 0 12px;font-size:13px;color:#aeb8c9}#qo .c>div{display:flex;gap:8px}#qo .c button{position:static;flex:1;height:46px;border-radius:12px;font-size:16px;font-weight:700;cursor:pointer;touch-action:manipulation;background:#2b3744;color:#eef2f7}#qo .c button[data-y="1"]{background:#0d9e66;color:#fff}#qo .c.l button[data-y="1"]{background:#d83c54}`;
const L=s=>lay.querySelector(s);let dr=null,G=null,cur=0,askC='',askT=0;/* dr: 끌고 있거나 확인을 기다리는 가격 */
const undrag=()=>{dr=null;L('.c').hidden=true},gain=p=>(p-S.pos.entry)*S.pos.qty*(S.pos.side==='long'?1:-1),kind=p=>Math.abs(p-cur)<S.r.tick*1.5?null:(p>cur)===(S.pos.side==='long')?'tp':'sl';
/* hot: 손이나 마우스가 닿은 줄(new=평단, tp, sl). 손은 뗀 뒤 3초 동안 */
let hot='',hotT=0;const isHot=k=>hot===k&&Date.now()<hotT;
function hud(x,g,r,c,at){G=g;cur=c;const s=on&&S?.sym===sym&&S.pos?S:null;if(!s){for(const e of lay.querySelectorAll('.p'))e.hidden=true;return[]}
  const out=[],F='-apple-system,"Noto Sans CJK KR",sans-serif',line=(p,col,w)=>{const y=(Math.round(g.Y(p)*r)+.5)/r;if(y<0||y>g.ph)return;x.strokeStyle=col;x.lineWidth=w||1;x.setLineDash([3,3]);x.beginPath();x.moveTo(0,y);x.lineTo(g.W,y);x.stroke();x.setLineDash([])};x.textBaseline='middle';
  for(const k of['tp','sl']){const e=L(`.p[data-d=${k}]`),o=s.tps[k],h=isHot(k)||askC===k&&askT>Date.now();e.hidden=!o||dr?.k===k||!h;if(!o||dr?.k===k)continue;const v=gain(o.p),y0=g.Y(o.p),y=Math.max(11,Math.min(g.ph-11,y0)),up=k==='tp',t=(up?'익절 ':'손절 ')+pm(v);line(o.p,(up?'#0ecb81':'#f6465d')+(h?'':'70'),h?1.5:1);out.push([o.p,up,0,k]);
    if(h){e.className='p '+(up?'up':'dn');if(e.firstChild.textContent!==t)e.firstChild.textContent=t;e.lastChild.textContent=askC===k&&askT>Date.now()?'지우기':'✕';e.style.transform=`translate(${Math.max(6,g.pw-34)}px,${y-13}px) translateX(-100%)`}
    else{x.font='600 11px '+F;x.textAlign='right';x.lineWidth=3;x.lineJoin='round';x.strokeStyle='#10171db0';const b=y+(y0>g.ph-20?-8:y0<20?9:-8);x.strokeText(t,g.pw-34,b);x.fillStyle=up?'#3fe0a0b8':'#ff8495b8';x.fillText(t,g.pw-34,b);x.textAlign='left'}}
  if(!dr&&at&&isHot('new')){const y=(Math.round(g.Y(s.pos.entry)*r)+.5)/r;x.strokeStyle=s.pos.side==='long'?'#0ecb81':'#f6465d';x.lineWidth=1.5;x.beginPath();x.moveTo(at[0],y);x.lineTo(g.pw,y);x.stroke();x.font='600 12px '+F;const t='↕ 끌어서 익절·손절',w=x.measureText(t).width+14,l=at[0]+6;x.fillStyle='#10171dd9';x.beginPath();x.roundRect?x.roundRect(l,at[1]-10,w,20,6):x.rect(l,at[1]-10,w,20);x.fill();x.fillStyle='#eef2f7';x.fillText(t,l+7,at[1]+.5)}
  if(dr){const v=gain(dr.p),win=v>=0,a=g.Y(s.pos.entry),y=g.Y(dr.p),col=win?'#0ecb81':'#f6465d',t0=Math.max(0,Math.min(a,y));x.fillStyle=col+'24';x.fillRect(0,t0,g.pw,Math.max(0,Math.min(g.ph,Math.max(a,y))-t0));line(dr.p,col,1.5);const t=(win?'예상 이익 ':'예상 손실 ')+pm(v);x.font='700 13px '+F;x.textAlign='left';const w=x.measureText(t).width+16,b=Math.max(13,Math.min(g.ph-13,y+(y<a?-15:15)));x.fillStyle='#10171dd0';x.beginPath();x.roundRect?x.roundRect(8,b-12,w,24,7):x.rect(8,b-12,w,24);x.fill();x.fillStyle=win?'#3fe0a0':'#ff8495';x.fillText(t,16,b+.5);out.push([dr.p,win,1,'dr'])}return out}
/* 줄 잡기: 차트(btc.html)의 손가락 동작이 부름. y는 차트 안의 세로 위치 */
let y0=0,p0=0;const ready=()=>on&&!busy&&S?.sym===sym&&S.pos&&G,
ends=()=>{const c=L('.c'),k=dr&&kind(dr.p);if(!k){undrag();QK.paint();return say('위나 아래로 더 끌어 주세요')}dr.k=k;const v=gain(dr.p);c.className='c'+(k==='sl'?' l':'');L('.c p').textContent=`${k==='tp'?'익절':'손절'} ${money(dr.p,S.r.tick)} · 예상 ${pm(v)}`;L('.c small').textContent='이 가격에 닿으면 시장가로 전부 정리해요'+(desk.mode==='real'?'':' (연습)');c.hidden=false;QK.paint()},
grip={hit(y,tol){if(!ready())return'';let b='',m=tol;for(const[k,p]of[['new',S.pos.entry],['tp',S.tps.tp?.p],['sl',S.tps.sl?.p],['dr',dr?.p]]){if(!p)continue;const d=Math.abs(G.Y(p)-y);if(d<m||d===m&&k==='dr'){m=d;b=k}}return b},
  hot(k,ms){const c=hot!==k||!isHot(k);if(k){hot=k;hotT=Date.now()+(ms||3000);if(ms!==1e9)setTimeout(()=>QK.paint(),(ms||3000)+30)}else{if(!hot)return;hot=''}if(c)QK.paint()},
  seat:{},tagHit(y){if(!ready())return'';let b='',m=12;for(const k in this.seat){const d=Math.abs(this.seat[k]-y);if(d<m&&(k==='new'||k==='dr'&&dr||S.tps[k])){m=d;b=k}}return b},
  down(k,y){if(!ready())return false;p0=k==='new'?S.pos.entry:k==='dr'?dr?.p:S.tps[k]?.p;if(!p0)return false;y0=y-G.Y(p0);return true},
  move(y){if(!ready())return;const v=Math.max(2,Math.min(G.ph-2,y-y0));dr={p:+fit(G.P(v),S.r.tick)};dr.k=kind(dr.p);L('.c').hidden=true;QK.paint()},
  up(ok){hot='';if(ok&&dr&&S?.pos)ends();else{undrag();QK.paint()}}};
/* 떠 있는 이름표를 잡고 끌어도 됨 */
{let id=null,mv=false,s0=0;const Y=e=>e.clientY-wrap.getBoundingClientRect().top;
lay.addEventListener('pointerdown',e=>{const b=e.target.closest('[data-d]');if(!b||e.target.closest('[data-c]')||e.button>0||id!==null||!grip.down(b.dataset.d,Y(e)))return;id=e.pointerId;mv=false;s0=e.clientY;try{lay.setPointerCapture(id)}catch(x){}});
lay.addEventListener('pointermove',e=>{if(e.pointerId!==id||!mv&&Math.abs(e.clientY-s0)<5)return;mv=true;grip.move(Y(e))});
const up=e=>{if(e.pointerId!==id)return;id=null;if(mv)grip.up(e.type==='pointerup')};lay.addEventListener('pointerup',up);lay.addEventListener('pointercancel',up)}
lay.addEventListener('click',e=>{const y=sym,b=e.target.closest('[data-y]'),c=e.target.closest('[data-c]')?.dataset.c;if(b&&dr&&!busy){const d=dr;undrag();QK.paint();if(b.dataset.y==='1')act(()=>desk.guard(y,d.k,d.p))}
  else if(c&&!busy){if(askC===c&&askT>Date.now()){askT=0;act(async()=>{await desk.drop1(y,c);desk.fast=null;askC='';return(c==='tp'?'익절':'손절')+'을 지웠어요'})}else{askC=c;askT=Date.now()+3000;grip.hot(c);QK.paint();setTimeout(()=>QK.paint(),3050)}}});

/* 익절이나 손절로 정리된 뒤 남은 반대쪽 주문 지우기. 단축키가 꺼져 있어도 앱이 켜져 있으면 확인함 */
setInterval(async()=>{const D=desk;if(!live||!D||busy||D.wipe)return;for(const y of Object.keys(D.d.tps)){if(on&&y===sym)continue;D.wipe=1;try{if(D.mode!=='real')await D.api.pub('/fapi/v1/ticker/bookTicker',{symbol:y});const p=(await D.api.call('account.position',{symbol:y})).filter(p=>p.symbol===y);if(p.length&&!p.some(p=>+p.positionAmt))for(const k of['tp','sl'])await D.drop1(y,k)}catch(e){}D.wipe=0}if(!on&&!Object.keys(D.d.tps).length)D.api.drop()},10000);

/* 컴퓨터 자판: 1 2 = 틱매수, 3 4 = 틱매도. 버튼이 떠 있을 때만. 꾹 눌러도 한 번만 */
addEventListener('keydown',e=>{if(!on||e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.target.closest?.('input,textarea')||document.getElementById('qkd'))return;const i='1234'.indexOf(e.key);if(i<0)return;e.preventDefault();const b=box.querySelectorAll('.g button')[i];if(!b.disabled)b.click()});

/* 키 보관 */
const db=(mode,fn)=>new Promise((ok,no)=>{const o=indexedDB.open('qk',1);o.onupgradeneeded=()=>o.result.createObjectStore('k');o.onerror=()=>no(o.error);o.onsuccess=()=>{const t=o.result.transaction('k',mode),r=fn(t.objectStore('k'));t.oncomplete=()=>{o.result.close();ok(r.result)};t.onerror=t.onabort=()=>{o.result.close();no(t.error)}}});
function start(c){desk?.api.drop();desk=c?new Desk(new Api(c.key,c.secret),'real'):new Desk(new Paper(),'paper');S=null;err='';seq++;draw();load()}
function setup(){const real=desk?.mode==='real',d=document.createElement('div');d.id='qkd';const web=/iPhone|iPad/.test(navigator.userAgent)&&!(top.navigator.standalone);
  d.innerHTML=!REAL_OK?`<div><h3>연습 중이에요</h3><p>가격은 진짜, 돈은 가짜라 마음껏 눌러 봐도 돼요. 바이낸스 연결은 주문 시험이 끝나면 열려요.</p><label for="q3">연습 시드 (달러, 비우면 가진 돈 전체)</label><input id="q3" inputmode="decimal" autocomplete="off" value="${desk?.d.fixed||''}"><p class="er" role="alert"></p><div class="r"><button data-x="no">닫기</button><button class="y" data-x="seed">저장</button></div><div class="r"><button data-x="zero">연습 처음부터 다시 ($1,000)</button></div></div>`:`<div><h3>바이낸스 연결</h3>${real?'<p>연결돼 있어요. 버튼을 누르면 진짜 주문이 나가요.</p>':`<p>지금은 연습이에요. 가격은 진짜, 돈은 가짜라 마음껏 눌러 봐도 돼요.</p><ol><li>바이낸스 <b>API 관리</b>에서 <b>시스템 생성</b> 키를 만들어요</li><li><b>IP 제한</b>에 집 와이파이 IP를 넣어요 (네이버에 "내 아이피" 검색)</li><li><b>선물</b>만 켜고 <b>출금은 꼭 꺼 두세요</b></li><li>키 두 개를 아래에 붙여 넣어요. 채팅에는 보내지 마세요</li></ol>${web?'<p style="color:#ffd35c">사파리 말고 홈 화면 앱에서 넣어 주세요. 여기서 넣으면 홈 화면 앱에는 안 넘어가요.</p>':''}<label for="q1">API 키</label><input id="q1" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"><label for="q2">시크릿 키</label><input id="q2" type="password" autocomplete="off">`}<label for="q3">시드 (달러, 비우면 선물 지갑 전체)</label><input id="q3" inputmode="decimal" autocomplete="off" value="${desk?.d.fixed||''}"><p class="er" role="alert"></p><div class="r"><button data-x="no">닫기</button><button class="y" data-x="ok">${real?'시드 저장':'연결하기'}</button></div>${real?'<div class="r"><button class="del" data-x="del">연결 끊고 키 지우기</button></div>':'<div class="r"><button data-x="seed">연습 시드만 저장</button></div>'}</div>`;
  const g=i=>d.querySelector(i),E=t=>{g('.er').textContent=t},end=()=>{d.remove();draw()},seed=()=>{const t=g('#q3').value.replace(/[$,\s]/g,''),v=Number(t||0);if(!(v>=0&&isFinite(v))){E('시드는 숫자로 적어 주세요');return null}return v},put=(k,v)=>{k.d.fixed=v;k.d.day='';k.d.seed=0;k.fast=k.wal=null;k.save()};
  d.addEventListener('click',async e=>{const b=e.target.closest('button'),x=b?.dataset.x;if(!x)return;if(x==='no')return end();if(x==='zero'){for(const k of['qkpaper','qkdata-paper'])localStorage.removeItem(k);end();start(null);return say('처음부터 다시 시작해요')}const v=seed();if(v==null)return;
    if(x==='seed'||x==='ok'&&real){put(desk,v);end();say('시드를 저장했어요');return load()}
    if(x==='del'){if(b.dataset.y!=='1'){b.dataset.y='1';b.textContent='한 번 더 누르면 지워요';return}await db('readwrite',s=>s.delete('key')).catch(()=>{});end();start(null);return say('키를 지웠어요. 이제 연습이에요. 바이낸스에서도 API 키를 삭제해 주세요')}
    const key=g('#q1').value.trim(),sec=g('#q2').value.trim(),good=/^[A-Za-z0-9]{40,}$/;if(!good.test(key)||!good.test(sec))return E('키가 비었거나 덜 복사됐어요. 시스템 생성 키인지 확인해 주세요');b.disabled=true;E('확인하는 중이에요');
    try{const secret=await crypto.subtle.importKey('raw',new TextEncoder().encode(sec),{name:'HMAC',hash:'SHA-256'},false,['sign']),t=new Api(key,secret);try{await t.call('v2/account.balance')}finally{t.drop()}const c={key,secret};await db('readwrite',s=>s.put(c,'key'));g('#q1').value=g('#q2').value='';navigator.storage?.persist?.().catch(()=>{});end();start(c);put(desk,v);say('연결됐어요. 지금부터 진짜 주문이에요')}
    catch(x){E(x instanceof Oops?x.message:'연결하지 못했어요 ('+String(x?.message||x).slice(0,80)+')')}finally{b.disabled=false}});
  document.body.append(d)}
const QK=window.QK={syms:[],paint(){},hud,grip,set(o){const c=o.sym!==sym,w=on;sym=o.sym;on=o.on;live=o.live;if(c){S=null;err='';sure=0;seq++;say('');undrag();cur=0}if(!on){clearTimeout(timer);seq++;if(w){undrag();QK.paint();if(!Object.keys(desk?.d.tps||{}).length||!live)desk?.api.drop()}return}if(c||!w){draw();load()}},
/* 차트에 그릴 것: 평단, 걸어 둔 주문, 체결된 자리. 30초 넘게 새로 못 읽었으면 안 그림 */
marks(y){const s=S;if(!on||!desk||!s||s.sym!==y||Date.now()-s.at>3e4)return null;return{paper:desk.mode!=='real',pos:s.pos,tick:s.r.tick,tps:s.tps,ord:[...s.ins.map(o=>({p:o.price,u:o.u,b:o.side==='long',c:0})),...s.outs.map(o=>({p:o.price,u:o.u,b:o.side!=='long',c:1}))],fills:desk.d.fills.filter(f=>f.s===y)}}};
/* 키가 있는데 못 읽으면 연습으로 몰래 넘어가지 않고 알려 줌 */
if(!REAL_OK)start(null);else db('readonly',s=>s.get('key')).then(c=>start(c||null),()=>{start(null);say('이 브라우저에서는 키를 저장할 수 없어요. 연습만 돼요',true)});
})();
