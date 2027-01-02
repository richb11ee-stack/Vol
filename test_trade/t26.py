# 다른 앱에 갔다 왔을 때: 죽은 연결을 기다리지 않고 바로 새로 읽고, 바로 주문이 되는지(2027-01-02에 확인: 돌아오면 주문 쪽을 새로 시작해서 0.1~0.3초 안에 새 상태)
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
HIDE="""(h)=>{Object.defineProperty(document,'hidden',{get:()=>h,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"""
with sync_playwright() as pw:
    for who in(('b',),('o',)):
        nm='바이낸스' if who[0]=='b' else 'OKX';w=World();X=w.b if who[0]=='b' else w.o;b,c,g,E=go(pw,w,who=who,ls=dict(trex=who[0]));R=lambda:g.inner_text('#qk .a').replace('\n',' ')
        OK(f'{nm}: 처음에는 포지션 없음','포지션 없음' in R(),R())
        # 가려진 사이 연결이 죽음(답이 안 옴) + 그사이 거래소에서 포지션이 생김
        g.evaluate(HIDE,True);X['mute']=True;g.wait_for_timeout(4200)
        if who[0]=='b':X['pos']['ZECUSDT']=dict(a=1.2,e=w.px+2)
        else:X['pos']['ZEC-USDT-SWAP']=dict(a=12,e=w.px+2)
        X['mute']=False;t0=time.time();g.evaluate(HIDE,False);ok=False
        for i in range(40):
            g.wait_for_timeout(100)
            if '롱' in R() and '없음' not in R():ok=True;break
        dt=time.time()-t0;print(f'   {nm}: 돌아온 뒤 새 상태가 보이기까지 {dt:.2f}초',flush=True)
        OK(f'{nm}: 돌아오면 3초 안에 새 상태(그사이 생긴 포지션)가 보임',ok and dt<3,(dt,R()))
        OK(f'{nm}: 돌아온 뒤 버튼이 살아 있음',g.locator('#qk [data-k=sell][data-n="1"]').is_enabled())
        n0=len(X['ord']);g.locator('#qk [data-k=sell][data-n="1"]').tap();g.wait_for_timeout(1500);OK(f'{nm}: 돌아온 뒤 누르면 주문 1개',len(X['ord'])==n0+1,len(X['ord'])-n0)
        if who[0]=='b':
            # 익절·손절을 걸어 둔 사람은 가려져도 연결을 그대로 둠 → 그 연결이 조용히 죽은 경우(답이 안 옴)에도 돌아오면 바로 새 연결로 읽어야 함
            g.locator('#qk [data-k=cancel]').tap();g.wait_for_timeout(1500)
            g.evaluate("()=>{const d=JSON.parse(localStorage['trd-b']);d.tps.ZEC={side:'long',sl:{i:'x1',p:700,a:'',t:Date.now()}};localStorage['trd-b']=JSON.stringify(d);localStorage.trtp='1'}");g.wait_for_timeout(1500)
            n_=len(w.bs);g.evaluate(HIDE,True);g.wait_for_timeout(1200);OK('익절·손절이 있으면 가려져도 주문 연결을 안 끊음(전과 같음)',len(w.bs)==n_,(n_,len(w.bs)))
            w.dead=set(w.bs);g.wait_for_timeout(3200);X['pos']['ZECUSDT']=dict(a=2.4,e=w.px+2);t0=time.time();g.evaluate(HIDE,False);ok=False;q0=R()
            for i in range(60):
                g.wait_for_timeout(100)
                if R()!=q0 and '롱' in R():ok=True;break
            dt=time.time()-t0;print(f'   바이낸스: 죽은 연결을 들고 돌아온 뒤 새 상태까지 {dt:.2f}초',flush=True)
            OK('죽은 연결을 들고 돌아와도 3초 안에 새 상태',ok and dt<3,(dt,q0,R()))
            n0=len(X['ord']);g.locator('#qk [data-k=sell][data-n="1"]').tap();g.wait_for_timeout(1500);OK('그 뒤 누르면 주문 1개',len(X['ord'])==n0+1,len(X['ord'])-n0)
        OK(f'{nm}: 오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
