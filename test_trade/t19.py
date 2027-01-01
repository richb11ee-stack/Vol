# 모든 종목 레버리지: 앱 계산만 한 번에 바꿈. 거래소에는 아무것도 안 보내고, 포지션이 있는 종목은 그대로 둠
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
with sync_playwright() as pw:
    w=World();B=w.b;B['pos']['BTCUSDT']=dict(a=0.01,e=w.px*60.6)
    b,c,g,E=go(pw,w,who=('b',));Z=lambda:g.inner_text('#qk .z').replace('\n',' ');SAY=lambda:g.inner_text('#qk .t')
    D=lambda:g.evaluate("JSON.parse(localStorage['trd-b']||'{}')");n0=len(B['calls'])
    sends=lambda:[m for m,a in B['calls'][n0:] if 'order' in m or 'lever' in m.lower()]
    OK('처음: 1개 증거금 $25(크기 500 ÷ 거래소 20배)','1개 $25' in Z(),Z())
    g.tap('#qk .lv');g.wait_for_timeout(300);OK('레버리지 창에 모든 종목 단추',g.locator('#qkd [data-x=all]').inner_text()=='모든 종목')
    g.tap('#qkd [data-l="10"]');g.tap('#qkd [data-x=all]');g.wait_for_timeout(300)
    OK('한 번 누르면 묻기만 함(아직 안 바뀜)',g.locator('#qkd [data-x=all]').inner_text()=='전체 확인' and not D().get('levAll') and '1개 $25' in Z(),(g.locator('#qkd [data-x=all]').inner_text(),D().get('levAll')))
    g.tap('#qkd [data-l="3"]');g.wait_for_timeout(150);OK('배수를 바꾸면 다시 처음부터 물음',g.locator('#qkd [data-x=all]').inner_text()=='모든 종목')
    g.tap('#qkd [data-l="10"]');g.tap('#qkd [data-x=all]');g.wait_for_timeout(200);g.tap('#qkd [data-x=all]');g.wait_for_timeout(1800)
    d=D();OK('두 번 누르면 모든 종목 10배',d.get('levAll')==10 and '모든 종목을 10배' in SAY(),(d.get('levAll'),SAY()))
    OK('이 종목(ZEC) 1개 크기가 바뀜','1개 $50' in Z(),Z())
    OK('포지션을 든 BTC는 그대로 5배로 남기고 알려 줌',d['levs'].get('BTC')==5 and 'BTC' in SAY(),(d['levs'],SAY()))
    OK('거래소에는 주문도 레버리지 요청도 안 보냄',not sends() and not B['ord'],sends())
    OK('거래소 앱에서 맞추라고 안내','바이낸스 앱' in SAY(),SAY())
    for s,want in(('ETH','1개 $50'),('BTC','1개 $25')):
        g.evaluate("s=>{const o=JSON.parse(localStorage.btcliq||'{}');o.sym=s;localStorage.btcliq=JSON.stringify(o)}",s);g.reload();g.wait_for_timeout(5500);OK(f'{s}: {want}',want in Z(),Z())
    # 종목 하나만 바꾸는 것은 그대로(포지션이 있으면 못 바꿈)
    g.locator('#qk .lv').dispatch_event('click');g.wait_for_timeout(300);g.locator('#qkd [data-l="3"]').dispatch_event('click');g.locator('#qkd [data-x=ok]').dispatch_event('click');g.wait_for_timeout(1500);OK('BTC 하나만 바꾸기: 포지션이 있어 못 바꿈(그대로)','못 바꿔요' in SAY() and D()['levs'].get('BTC')==5,SAY())
    g.evaluate("()=>{const o=JSON.parse(localStorage.btcliq||'{}');o.sym='ETH';localStorage.btcliq=JSON.stringify(o)}");g.reload();g.wait_for_timeout(5500)
    g.locator('#qk .lv').dispatch_event('click');g.wait_for_timeout(300);g.locator('#qkd [data-l="3"]').dispatch_event('click');g.locator('#qkd [data-x=ok]').dispatch_event('click');g.wait_for_timeout(1500);d=D();OK('ETH 하나만 3배: 그 종목만 바뀜',d['levs'].get('ETH')==3 and d.get('levAll')==10 and '1개 $15' in Z(),(d['levs'],Z()))
    OK('끝까지 주문 없음',not sends() and not B['ord'],sends());OK('오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
