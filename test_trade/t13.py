# 주문 속도: 누르면 다른 것을 묻지 않고 바로 주문이 나감. OKX는 미리 받아 둔 맨 앞 호가를 씀(못 받으면 전처럼 물어봄)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
HOOK="""()=>{window.__t=[];window.__pre=[];let t0=0,pre=[];/* 빠른 주문(기본)은 손가락이 닿는 순간 나가므로 닿은 때부터 잼 */document.getElementById('qk').addEventListener('pointerdown',e=>{if(e.target.closest('[data-k=buy],[data-k=sell]')){t0=performance.now();pre=[]}},true);const S=WebSocket.prototype.send;WebSocket.prototype.send=function(m){if(t0&&typeof m==='string'&&m!=='ping'){if(m.includes('order.place')||m.includes('"op":"order"')){__t.push(+(performance.now()-t0).toFixed(2));__pre.push(pre);t0=0}else pre.push(m.slice(0,60))}return S.apply(this,arguments)};const f=window.fetch;window.fetch=function(u){if(t0)pre.push('fetch '+String(u).slice(-44));return f.apply(this,arguments)}}"""
def cyc(g,n):
    for i in range(n):
        g.locator('#qk [data-k=buy][data-n="1"]').tap();g.wait_for_timeout(1300+137*i);g.locator('#qk [data-k=cancel]').tap();g.wait_for_timeout(1500+211*i)
with sync_playwright() as pw:
    w=World();B=w.b;b,c,g,E=go(pw,w);g.evaluate(HOOK);g.wait_for_timeout(1500);n0=len([1 for m,p in B['calls'] if m=='account.position' or m=='v2/account.position']);g.wait_for_timeout(10000);n1=len([1 for m,p in B['calls'] if m=='account.position' or m=='v2/account.position'])
    OK('바이낸스: 상태를 1초에 한 번쯤 읽음(10초에 8~13번)',8<=n1-n0<=13,n1-n0)
    cyc(g,7);t=g.evaluate("__t");pre=g.evaluate("__pre");OK('바이낸스: 일곱 번 모두 누른 뒤 다른 요청 없이 바로 주문',len(t)==7 and all(not p for p in pre),pre);OK('바이낸스: 누른 뒤 주문이 나가기까지 10ms 안',max(t)<10,t);print('   바이낸스 누름→보냄 ms',sorted(t))
    o=[x for x in B['ord'].values()];OK('바이낸스: 주문 내용은 그대로(틱, 맨 앞 호가, 한 번에 하나)',len(o)==7 and all(x['type']=='LIMIT' and x.get('priceMatch','QUEUE')=='QUEUE' for x in o),o[-1]);OK('오류 없음 b',not E,E[:3]);b.close()
    # OKX: 미리 받은 호가
    w=World();O=w.o;b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));g.evaluate(HOOK);g.wait_for_timeout(2500);OK('OKX: 맨 앞 호가를 미리 받아 둠',len(w.pub)==1 and w.pub[0][1]=='ZEC-USDT-SWAP',w.pub and w.pub[0][1])
    r0=len(O['rest']);cyc(g,4);tk=[x for x in O['rest'][r0:] if 'market/ticker' in x[1]];t=g.evaluate("__t");pre=g.evaluate("__pre");od=list(O['ord'].values())
    OK('OKX: 누른 뒤 시세를 따로 안 묻고 바로 주문',len(t)==4 and not tk and all(not p for p in pre),(tk,pre));OK('OKX: 가격은 맨 앞 매수 호가, post_only',len(od)==4 and all(x['ordType']=='post_only' and abs(float(x['px'])-w.px)<1e-9 for x in od),od[-1]);OK('OKX: 10ms 안',max(t)<10,t);print('   OKX 누름→보냄 ms',sorted(t))
    w.feed(w.px+1.23);g.wait_for_timeout(1500);g.locator('#qk [data-k=buy][data-n="1"]').tap();g.wait_for_timeout(1300);x=list(O['ord'].values())[-1];OK('OKX: 가격이 움직이면 새 호가로 걸림',abs(float(x['px'])-w.px)<1e-9,(x['px'],w.px));OK('오류 없음 o',not E,E[:3]);b.close()
    # OKX: 호가를 못 받는 경우 전처럼 물어봄
    w=World();w.BBO=False;O=w.o;b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));g.evaluate(HOOK);g.wait_for_timeout(2500);cyc(g,2);tk=[p for p in g.evaluate('__pre') if any('market/ticker' in q for q in p)];od=list(O['ord'].values())
    OK('OKX: 미리 받은 호가가 없으면 전처럼 시세를 묻고 주문',len(tk)==2 and len(od)==2 and all(abs(float(x['px'])-w.px)<1e-9 for x in od),(len(tk),od[-1] if od else None));OK('오류 없음 o2',not E,E[:3]);b.close()
print('결과',OKN)
