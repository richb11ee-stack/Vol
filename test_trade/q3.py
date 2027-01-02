# 빠른 주문을 켠 채 막 누르기: 응답이 느린 거래소(0.3초)에서 아무 버튼이나 220번. 10개를 넘지 않는지, 오류가 없는지
import sys,os,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
with sync_playwright() as pw:
    for lag in(0,.3):
        w=World();w.b['lag']=lag;b,c,g,E=go(pw,w,ls=dict(trquick='1'));random.seed(11);mx=0;S=['#qk [data-k=buy][data-n="1"]','#qk [data-k=buy][data-n="2"]','#qk [data-k=buy][data-n="3"]','#qk [data-k=sell][data-n="1"]','#qk [data-k=sell][data-n="2"]','#qk [data-k=sell][data-n="3"]','#qk [data-k=cancel]','#qk [data-k=half]','#qk [data-k=all]','#qk [data-k=close]','#qk [data-m="1"]','#qk [data-m=""]']
        for i in range(110):
            s=random.choice(S)
            try:g.locator(s).tap(timeout=300,force=True)
            except Exception:pass
            if random.random()<.4:w.feed(w.px+random.uniform(-1.5,1.5))
            g.wait_for_timeout(random.choice([30,120,400,1100]));x=w.b['pos'].get('ZECUSDT');mx=max(mx,abs(x['a']*x['e']) if x else 0)
        g.wait_for_timeout(2500);pend=sum(float(o['origQty'])*float(o['price']) for o in w.b['ord'].values() if o['status']=='NEW' and not o.get('reduceOnly'))
        OK(f'빠른 주문 + 막 누르기(응답 지연 {lag}초): 10개(5000달러어치)를 안 넘음',mx<=5000*1.02,mx);OK(f'빠른 주문 + 막 누르기(응답 지연 {lag}초): 화면 오류 없음',not E,E[:4]);print('   최대',round(mx),'주문 수',len(w.b['ord']),flush=True);b.close()
print('결과',OKN)
