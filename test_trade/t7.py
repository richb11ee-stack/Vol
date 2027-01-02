# PC: 오른쪽 주문 칸, 포지션 카드, 걸어 둔 주문 하나씩 취소, 숫자키
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve();w=World();B=w.b
with sync_playwright() as pw:
    b,c,g,E=go(pw,w,vp=(1440,860),pc=True,who=('b','o'));TX=lambda s='#qk':g.inner_text(s).replace('\n',' ');Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''));last=lambda:list(B['ord'].values())[-1];NP=lambda:len([1 for m,_ in B['calls'] if m=='order.place'])
    R=g.evaluate("(()=>{const a=document.getElementById('wrap').getBoundingClientRect(),q=document.getElementById('qk').getBoundingClientRect(),c=document.getElementById('c');return{wr:a.right,ql:q.left,qr:q.right,qt:q.top,wt:a.top,qh:q.height,wh:a.height,sh:document.getElementById('qk').scrollHeight,cw:c.width/devicePixelRatio,ww:a.width}})()")
    OK('주문 칸이 차트 오른쪽에 붙고 차트를 안 가림',abs(R['wr']-R['ql'])<1.5 and abs(R['qr']-1440)<1.5 and abs(R['qt']-R['wt'])<1.5 and abs(R['qh']-R['wh'])<1.5,R);OK('차트가 줄어든 폭에 맞게 다시 그려짐',abs(R['cw']-R['ww'])<1.5,R);OK('주문 칸이 스크롤 없이 한 화면에 들어옴',R['sh']<=R['qh']+1,R)
    OK('포지션 없을 때: 빈 카드와 금액이 적힌 버튼','포지션 없음' in TX('#qk .cd') and '$500' in TX('#qk .by') and '$1,500' in TX('#qk .by'),TX())
    OK('숫자키는 처음에 꺼져 있고 키 표시도 안 보임',g.get_attribute('#qk .kb','aria-pressed')=='false' and not g.locator('#qk .g kbd').first.is_visible())
    n=NP();g.locator('#c').click(position={'x':300,'y':200});g.keyboard.press('1');g.keyboard.press('4');g.wait_for_timeout(900);OK('꺼져 있으면 숫자를 눌러도 주문이 안 나감',NP()==n,NP()-n)
    g.click('#qk .kb');g.wait_for_timeout(300);OK('켜면 버튼에 키가 보임',g.locator('#qk .g kbd').first.is_visible() and g.get_attribute('#qk .kb','aria-pressed')=='true')
    g.keyboard.press('1');g.wait_for_timeout(1200);o=last();OK('1 = 틱 롱 1개',NP()==n+1 and o['side']=='BUY' and o['type']=='LIMIT' and abs(float(o['origQty'])*w.px-500)<1,o)
    OK('걸어 둔 주문이 목록에 뜸','롱 1개' in TX('#qk .ol') and g.locator('#qk .oh').is_visible(),TX('#qk .ol'))
    g.keyboard.press('2');g.wait_for_timeout(1200);OK('2 = 롱 2개 추가로 걸림',NP()==n+2 and len(g.locator('#qk .ol [data-o]').all())==2,TX('#qk .ol'))
    first=g.locator('#qk .ol [data-o]').first.get_attribute('data-o');g.locator('#qk .ol [data-o]').first.click();g.wait_for_timeout(1300);OK('목록의 ✕는 그 주문만 취소',B['ord'][first]['status']=='CANCELED' and len([o for o in B['ord'].values() if o['status']=='NEW'])==1 and len(g.locator('#qk .ol [data-o]').all())==1,[o['status'] for o in B['ord'].values()])
    g.keyboard.press('c');g.wait_for_timeout(1300);OK('C = 모두 취소',not [o for o in B['ord'].values() if o['status']=='NEW'] and g.locator('#qk .oh').is_hidden())
    g.keyboard.press('w');g.wait_for_timeout(200);OK('W = 시장가 모드',g.locator('#qk .k [data-m="1"]').get_attribute('aria-pressed')=='true');g.keyboard.press('5');g.wait_for_timeout(1600);o=last();OK('5 = 시장가 숏 2개',o['type']=='MARKET' and o['side']=='SELL' and B['pos']['ZECUSDT']['a']<0,o)
    t=TX('#qk .cd');OK('포지션 카드: 숏 2개, 수량, 손익, 평단, 익절·손절 안내','숏' in t and '2개' in t and 'ZEC' in t and '평단' in t and '아래로 끌기' in t and '위로 끌기' in t and '$' in TX('#qk .p2'),t)
    OK('숏을 들면 롱 버튼이 숏정리로','숏정리' in TX('#qk .by') and '줄이기' in TX('#qk .by'),TX('#qk .by'))
    # 꾹 누르기, 조합키, 글자 칸
    n=NP();g.keyboard.down('4');
    for i in range(6):cd=None;g.keyboard.down('4')
    g.keyboard.up('4');g.wait_for_timeout(1500);OK('꾹 눌러도 한 번만',NP()==n+1,NP()-n)
    n=NP();g.keyboard.press('Control+1');g.keyboard.press('Shift+1');g.keyboard.press('Alt+4');g.wait_for_timeout(800);OK('Ctrl·Shift·Alt와 같이 누르면 안 나감',NP()==n,NP()-n)
    g.click('#qk .lv');g.wait_for_timeout(300);g.click('#qkd #q4');g.keyboard.type('1');g.keyboard.press('4');g.wait_for_timeout(700);OK('창이 떠 있거나 글자를 적을 때는 안 나감',NP()==n and g.input_value('#qkd #q4').endswith('14'),(NP()-n,g.input_value('#qkd #q4')));g.screenshot(path='shots/q2.png');g.click('#qkd [data-x=no]');g.wait_for_timeout(300)
    # 익절 끌기 → 카드에 표시 → 카드에서 지우기
    a=g.evaluate("(()=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,7)==='new')r.push(y);return r})()");bb=g.locator('#c').bounding_box();y=bb['y']+(a[0]+a[-1])/2;g.mouse.move(400,y);g.wait_for_timeout(200);g.mouse.down()
    for i in range(1,12):g.mouse.move(400,y+i*8);g.wait_for_timeout(16)
    g.mouse.up();g.wait_for_timeout(400);g.click('#qo [data-y="1"]');g.wait_for_timeout(1400);OK('익절을 걸면 카드에 가격과 예상 이익이 뜸',len(B['alg'])==1 and '+$' in TX('#qk .p3') and g.locator('#qk .p3 [data-c=tp]').is_visible(),TX('#qk .p3'))
    g.click('#qk .p3 [data-c=tp]');g.wait_for_timeout(300);OK('카드의 ✕는 한 번 누르면 "지우기"로',g.inner_text('#qk .p3 [data-c=tp]')=='지우기' and len(B['alg'])==1);g.click('#qk .p3 [data-c=tp]');g.wait_for_timeout(1400);OK('한 번 더 누르면 익절이 지워짐',not B['alg'] and '아래로 끌기' in TX('#qk .p3'),TX('#qk .p3'))
    # 손익이 가격 따라 바로 바뀜
    p0=g.inner_text('#qk .pl');w.feed(w.px-3);g.wait_for_timeout(500);p1=g.inner_text('#qk .pl');OK('가격이 움직이면 손익이 0.5초 안에 바뀜',p0!=p1 and p1.startswith('+'),(p0,p1))
    # 정리 키: 두 번
    g.keyboard.press('x');g.wait_for_timeout(300);OK('X 한 번: 한 번 더!가 뜨고 아직 안 나감','ZECUSDT' in B['pos'] and '한 번 더' in TX('#qk [data-k=close]'),TX('#qk .e'));g.screenshot(path='shots/q3.png');g.keyboard.press('x');g.wait_for_timeout(1700);OK('X 두 번: 시장가 정리','ZECUSDT' not in B['pos'] and '포지션 없음' in TX('#qk .cd'),B['pos'])
    g.keyboard.press('3');g.wait_for_timeout(1600);g.keyboard.press('q');g.keyboard.press('z');g.wait_for_timeout(300);n=NP();g.keyboard.press('h');g.wait_for_timeout(400);OK('H 한 번은 안 나감(두 번 눌러야 함)',NP()==n,NP()-n);g.keyboard.press('h');g.wait_for_timeout(1200);OK('H 두 번 = 반 정리(틱)',NP()==n+1 and last()['reduceOnly'],last());g.keyboard.press('c');g.wait_for_timeout(1200);g.keyboard.press('z');g.wait_for_timeout(250);g.keyboard.press('z');g.wait_for_timeout(1200);o=last();OK('Z 두 번 = 전부 정리(틱)',o['reduceOnly'] and abs(float(o['origQty'])-abs(B['pos']['ZECUSDT']['a']))<.002,o)
    # 거래소 바로 바꾸기
    g.click('#qk .xs [data-v=o]');g.wait_for_timeout(2600);OK('위의 OKX를 누르면 바로 OKX로','$2,000' in TX('#qk .z') and g.get_attribute('#qk .xs [data-v=o]','aria-pressed')=='true',TX('#qk .z'));g.click('#qk .xs [data-v=b]');g.wait_for_timeout(2000)
    g.click('#qk .kb');g.wait_for_timeout(200);n=NP();g.keyboard.press('1');g.wait_for_timeout(700);OK('숫자키를 끄면 다시 안 나감',NP()==n,NP()-n)
    OK('PC 오류 없음',not E,E[:4]);b.close()
    # 검정 테마
    w2=World();b,c,g,E=go(pw,w2,vp=(1440,860),pc=True,ls=dict(theme='black',trkey='1'));g.click('#qk [data-m="1"]');g.click('#qk [data-k=buy][data-n="2"]');g.wait_for_timeout(1500);bg=g.evaluate("getComputedStyle(document.getElementById('qk')).backgroundColor");OK('검정 테마에서는 주문 칸도 검정',bg=='rgb(0, 0, 0)',bg);g.mouse.move(1435,60);g.screenshot(path='shots/q4.png');OK('검정 테마 오류 없음',not E,E[:3]);b.close()
    # 좁은 창
    w3=World();b,c,g,E=go(pw,w3,vp=(1000,700),pc=True);R=g.evaluate("(()=>{const a=document.getElementById('wrap').getBoundingClientRect(),q=document.getElementById('qk').getBoundingClientRect();return[a.width,q.width,q.right]})()");OK('좁은 창(1000x700)에서도 차트와 주문 칸이 나란히',R[0]>600 and abs(R[2]-1000)<1.5,R);g.screenshot(path='shots/q5.png');b.close()
print('결과',OKN)
