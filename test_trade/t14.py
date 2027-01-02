# OKX 종목 번호(instIdCode): OKX는 웹소켓 주문·취소에서 종목 이름 대신 번호만 받음. 이름만 보내면 50014로 거절됨(가짜 OKX도 똑같이 거절)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve();I='ZEC-USDT-SWAP';C=ICODE[I]
HOOK="""()=>{window.__t=[];window.__pre=[];let t0=0,pre=[];/* 빠른 주문(기본)은 손가락이 닿는 순간 나가므로 닿은 때부터 잼 */document.getElementById('qk').addEventListener('pointerdown',e=>{if(e.target.closest('[data-k=buy],[data-k=sell]')){t0=performance.now();pre=[]}},true);const S=WebSocket.prototype.send;WebSocket.prototype.send=function(m){if(t0&&typeof m==='string'&&m!=='ping'){if(m.includes('"op":"order"')){__t.push(+(performance.now()-t0).toFixed(2));__pre.push(pre);t0=0}else pre.push(m.slice(0,60))}return S.apply(this,arguments)};const f=window.fetch;window.fetch=function(u){if(t0)pre.push('fetch '+String(u).slice(-44));return f.apply(this,arguments)}}"""
def kit(g,O):
    R=lambda:g.inner_text('#qk .a').replace('\n',' ');SAY=lambda:g.inner_text('#qk .t')
    Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    def T(k,n=None,wt=1000):Bn(k,n).tap(timeout=4000);g.wait_for_timeout(wt)
    sent=lambda op=None:[a for m,a in O['calls'] if m in('order','cancel-order') and (not op or m==op)]
    good=lambda L:bool(L) and all(type(a.get('instIdCode')) is int and a['instIdCode']==C and 'instId' not in a for a in L)
    return R,SAY,T,sent,good
with sync_playwright() as pw:
    # 1) 보통 흐름: 틱·취소·시장가·정리 모두 번호로 나감
    w=World();O=w.o;b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));R,SAY,T,sent,good=kit(g,O);p=w.px
    T('buy',1);o=list(O['ord'].values());OK('틱 롱: OKX가 받아 줌(거절 없음)',len(o)==1 and o[0]['state']=='live' and '주문 걸어 둠' in R(),(SAY(),R()))
    OK('틱 롱: 종목 번호(정수)로 보내고 종목 이름은 안 보냄',good(sent('order')),sent('order'))
    T('cancel');g.wait_for_timeout(700);OK('주문 취소도 종목 번호로 나가고 취소됨',good(sent('cancel-order')) and o[0]['state']=='canceled' and '포지션 없음' in R(),(sent('cancel-order'),R()))
    g.tap('#qk [data-m="1"]');g.wait_for_timeout(200);T('buy',2,1600);OK('시장가 롱 2개 체결','롱 2개' in R() and O['pos'][I]['a']>0,(SAY(),R()))
    g.tap('#qk [data-m=""]');T('sell',1);w.feed(w.px+.6);g.wait_for_timeout(1400);OK('틱 정리 1개 체결 뒤 롱 1개','롱 1' in R(),R())
    T('close');T('close',None,1800);OK('시장가 정리: 포지션 없음','포지션 없음' in R() and I not in O['pos'],(SAY(),R()))
    A=sent();OK('이 흐름의 모든 주문·취소가 종목 번호로 나감(%d건)'%len(A),len(A)>=5 and good(A),A[-1]);OK('오류 없음 1',not E,E[:3])
    # 2) 사용자 폰과 같은 상태: 종목 규칙은 저장돼 있어서 다시 안 받는 경우(새로 열기). 번호는 열 때 한 번만 받음
    n0=O.get('inst',0);g.reload();g.wait_for_timeout(6500);n1=O.get('inst',0);R,SAY,T,sent,good=kit(g,O)
    OK('다시 열면 종목 번호를 미리 한 번만 받음(1초마다 묻지 않음)',n1-n0==1,n1-n0)
    g.evaluate(HOOK);k0=len(sent('order'));T('buy',1,1300);t=g.evaluate('__t');pre=g.evaluate('__pre');OK('다시 연 뒤 틱 롱: 받아 줌',len(sent('order'))==k0+1 and good(sent('order')[-1:]) and '주문 걸어 둠' in R(),(SAY(),R()))
    OK('누른 뒤 다른 요청 없이 바로 주문, 10ms 안',len(t)==1 and not pre[0] and t[0]<10,(t,pre));print('   OKX 누름→보냄 ms',t);T('cancel');OK('오류 없음 2',not E,E[:3]);b.close()
    # 3) 종목 번호를 못 받는 경우: 주문을 보내지 않고 알려 줌. 다시 받을 수 있게 되면 그때 나감
    w=World();O=w.o;b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));R,SAY,T,sent,good=kit(g,O);O['nocode']='down';g.reload();n0=O.get('inst',0);g.wait_for_timeout(7000);n1=O.get('inst',0)
    OK('번호를 못 받는 동안 3초에 한 번만 다시 물음',1<=n1-n0<=4,n1-n0)
    T('buy',1,1500);OK('번호가 없으면 주문을 보내지 않음',not sent('order') and not O['ord'],sent('order'));OK('못 보냈다고 알려 줌','종목 번호' in SAY() and '안 보냈' in SAY(),SAY());OK('걸어 둔 주문으로 남지 않음','포지션 없음' in R(),R())
    O['nocode']=None;g.wait_for_timeout(4500);T('buy',1,1300);OK('다시 받을 수 있게 되면 주문이 나감(한 번만)',len(sent('order'))==1 and good(sent('order')) and len(O['ord'])==1 and '주문 걸어 둠' in R(),(sent('order'),SAY(),R()));T('cancel');b.close()
    # 4) 목록에 번호가 안 실려 오는 경우도 주문을 보내지 않음
    w=World();O=w.o;O['nocode']='none';b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));R,SAY,T,sent,good=kit(g,O);T('buy',1,1500)
    OK('목록에 번호가 없으면 주문을 보내지 않음',not sent('order') and not O['ord'] and '종목 번호' in SAY(),(sent('order'),SAY()));b.close()
    # 5) 번호가 틀려서 OKX가 거절하면 그대로 알리고 다시 보내지 않음
    w=World();O=w.o;O['code']={I:999};b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));R,SAY,T,sent,good=kit(g,O);T('buy',1,1500)
    OK('거절된 주문은 다시 보내지 않음(한 번만 보냄)',len(sent('order'))==1 and sent('order')[0].get('instIdCode')==999 and not O['ord'],sent('order'));OK('거절됐다고 알려 줌','거래할 수 없는' in SAY() or '거절' in SAY(),SAY());b.close()
    # 6) 양방향(헤지) 계정인데 단방향으로 알고 있던 경우: 모드를 바꿔 한 번 다시 보낼 때도 번호로
    w=World();O=w.o;O['hedge']=True;b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o',okhedge=''));R,SAY,T,sent,good=kit(g,O);T('buy',1,1500);A=sent('order')
    OK('포지션 모드를 고쳐 다시 보낼 때도 종목 번호로',1<=len(A)<=2 and good(A) and 'posSide' in A[-1] and len(O['ord'])==1,A);b.close()
print('결과',OKN)
