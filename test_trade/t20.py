# 시드는 어느 종목을 보든 같아야 함: 종목을 바꾼 직후에도 다른 종목 손익이 빠지거나 두 번 더해지지 않음
import sys,os,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
with sync_playwright() as pw:
    w=World();B=w.b;B['pos']['BTCUSDT']=dict(a=0.01,e=w.px*60.6*1.02);B['pos']['ETHUSDT']=dict(a=-0.5,e=w.px*3.1*.97)
    b,c,g,E=go(pw,w,who=('b',));g.wait_for_timeout(2500)
    seed=lambda:float(re.search(r'시드 \$([\d,\.]+)',g.inner_text('#qk .z')).group(1).replace(',',''))
    sym=lambda:g.evaluate("JSON.parse(localStorage.btcliq||'{}').sym")
    s0=seed();print('   ZEC에서 시드',s0)
    seen=[]
    for i in range(2):
        g.locator('#ps button').nth(0).dispatch_event('click')
        for t in(900,1500,3000):
            g.wait_for_timeout(t)
            try:seen.append((sym(),seed()))
            except Exception as e:seen.append((sym(),None))
        g.evaluate("()=>history.length");
    print('   바꾼 뒤',seen)
    v=[x for _,x in seen if x is not None];OK('종목을 바꿔도 시드가 읽힘',len(v)>=4,seen)
    OK('종목을 바꾼 직후에도 시드가 같음(차이 2달러 안)',v and max(abs(x-s0) for x in v)<2,(s0,seen))
    OK('다른 종목으로 실제로 넘어갔음',any(s!='ZEC' for s,_ in seen),seen);OK('오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
