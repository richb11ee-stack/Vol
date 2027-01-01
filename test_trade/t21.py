# 폰 접기 단추: 글씨 두 줄(윗줄·시드)만 접히고 주문·정리 버튼은 남음. 접은 채로 틱 주문이 그대로 됨
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve();SHOT=len(sys.argv)>1
with sync_playwright() as pw:
    w=World();B=w.b;b,c,g,E=go(pw,w,who=('b',),scale=3 if SHOT else 2);g.wait_for_timeout(1200)
    vis=lambda s:g.locator(s).first.is_visible();H=lambda:g.evaluate("document.getElementById('qk').offsetHeight");live=lambda:[o for o in B['ord'].values() if o['status']=='NEW']
    h0=H();OK('처음: 펴져 있고 단추는 접기',g.inner_text('#qk .fd').startswith('접기') and vis('#qk .a') and vis('#qk .z'))
    if SHOT:g.screenshot(path='/tmp/fold0.png')
    g.tap('#qk .fd');g.wait_for_timeout(700);h1=H()
    OK('접으면 윗줄과 시드 줄이 숨음',not vis('#qk .a') and not vis('#qk .z') and not vis('#qk .s'))
    OK('주문·정리 버튼은 그대로 보임',vis('#qk [data-k=buy][data-n="1"]') and vis('#qk [data-k=sell][data-n="3"]') and vis('#qk [data-k=all]'))
    OK('주문 칸이 낮아져 차트가 커짐',h1<h0-40,(h0,h1));OK('단추가 펴기로 바뀌고 기억함',g.inner_text('#qk .fd').startswith('펴기') and g.evaluate("localStorage.trfold")=='1')
    if SHOT:g.screenshot(path='/tmp/fold1.png')
    n0=len(B['ord']);g.tap('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(1500);o=live()
    OK('접은 채로 틱 롱 1: 주문이 정확히 하나',len(B['ord'])==n0+1 and len(o)==1 and o[0]['side']=='BUY' and o[0]['type']=='LIMIT',o)
    OK('접혀 있어도 알림 글씨는 뜸','걸었어요' in g.inner_text('#qk .t'),g.inner_text('#qk .t'))
    g.tap('#qk [data-k=cancel]');g.wait_for_timeout(1500);OK('접은 채로 주문 취소',not live(),live())
    g.tap('#qk [data-k=sell][data-n="2"]');g.wait_for_timeout(1500);o=live();OK('접은 채로 틱 숏 2: 파는 주문 하나',len(o)==1 and o[0]['side']=='SELL',o);g.tap('#qk [data-k=cancel]');g.wait_for_timeout(1300)
    g.reload();g.wait_for_timeout(4500);OK('다시 켜도 접힌 그대로',not vis('#qk .a') and vis('#qk [data-k=buy][data-n="1"]'))
    g.tap('#qk .fd');g.wait_for_timeout(600);OK('펴면 다 보이고 기억도 풀림',vis('#qk .a') and vis('#qk .z') and not g.evaluate("localStorage.trfold"))
    OK('오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
