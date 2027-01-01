# 시드가 실시간으로 움직이고, 벌면 초록 +, 잃으면 빨강 -
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
with sync_playwright() as pw:
    for pc in(False,True):
        w=World();B=w.b;b,c,g,E=go(pw,w,vp=(1440,860) if pc else (375,812),pc=pc);tag='[PC] ' if pc else '[폰] ';Z=lambda:g.inner_text('#qk .z').replace('\n',' ');num=lambda:float(re.search(r'시드 \$([\d,]+\.\d\d)',Z()).group(1).replace(',',''))
        tap=(lambda s:g.click(s)) if pc else (lambda s:g.tap(s))
        OK(tag+'처음: 시드 $1,000.00, +/- 표시 없음',abs(num()-1000)<.005 and not g.locator('#qk .z em').all(),Z())
        tap('#qk [data-m="1"]');tap('#qk [data-k=buy][data-n="2"]');g.wait_for_timeout(1800);q=B['pos']['ZECUSDT']['a'];e=B['pos']['ZECUSDT']['e']
        w.feed(w.px+3);g.wait_for_timeout(700);v=num();want=1000+(w.px-e)*q;OK(tag+'가격이 오르면 0.7초 안에 시드가 같이 오름',abs(v-want)<.03,(v,want,Z()))
        em=g.locator('#qk .z em');OK(tag+'번 만큼 초록색 +',em.count()==1 and em.inner_text().startswith('+$') and 'up' in em.get_attribute('class') and g.evaluate("getComputedStyle(document.querySelector('#qk .z em')).color")=='rgb(47, 220, 140)',em.inner_text() if em.count() else Z())
        g.screenshot(path=f"shots/s{'p' if pc else 'm'}1.png")
        w.feed(w.px-7);g.wait_for_timeout(700);v=num();want=1000+(w.px-e)*q;em=g.locator('#qk .z em');OK(tag+'내리면 시드가 줄고 빨간색 -',abs(v-want)<.03 and em.inner_text().startswith('-$') and 'dn' in em.get_attribute('class'),(v,want,Z()))
        g.wait_for_timeout(3200);v=num();OK(tag+'거래소에서 다시 읽어도 같은 값',abs(v-want)<.03,(v,want))
        OK(tag+'1개 금액은 시작 시드 기준으로 그대로($100, 폰은 1개 크기 $500)',('$100' in Z() or '1개 $500' in Z()),Z())
        w.feed(e+5);g.wait_for_timeout(900);tap('#qk [data-k=close]');g.wait_for_timeout(300);tap('#qk [data-k=close]');g.wait_for_timeout(4200);v=num();em=g.locator('#qk .z em');OK(tag+'정리한 뒤에도 오늘 번 돈이 초록 +로 남음','ZECUSDT' not in B['pos'] and abs(v-B['bal'])<.03 and v>1000 and em.inner_text().startswith('+$'),(v,B['bal'],Z()))
        OK(tag+'오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
