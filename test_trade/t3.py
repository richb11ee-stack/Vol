# 켜고 끄기, 처음 안내, 연결 없음, 없는 종목, 거래소 바꾸기, PC 마우스, 앱 안에서, 막 누르기
import sys,os,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
with sync_playwright() as pw:
    # a. 처음 켜기
    w=World();b,c,g,E=go(pw,w,ls=dict(tron='0',trok=''));g.evaluate("localStorage.removeItem('trok')")
    OK('처음에는 주문 버튼이 안 보이고 주문 코드도 안 불러옴',g.locator('#qk').is_hidden() and g.evaluate("!window.TR"));n0=len(w.b['calls'])
    g.tap('#po');g.wait_for_timeout(600);g.screenshot(path='shots/c1.png');OK('포지션 창에 주문 버튼 켜기가 있음',g.locator('#psd [data-x=trade]').inner_text()=='주문 버튼 켜기',g.inner_text('#psd'))
    g.tap('#psd [data-x=trade]');g.wait_for_timeout(1500);OK('켜면 버튼이 뜨고, 동의 전에는 주문이 막혀 있음',g.locator('#qk').is_visible() and '눌러 주문을 켜' in g.inner_text('#qk .a') and g.locator('#qk [data-k=buy][data-n="1"]').is_disabled(),g.inner_text('#qk .a'))
    OK('동의 전에는 거래소에 주문 쪽 연결도 안 함',not [m for m,_ in w.b['calls'][n0:] if m in('account.position','v2/account.balance','order.place')],[m for m,_ in w.b['calls'][n0:]])
    g.tap('#qk .a>span');g.wait_for_timeout(400);g.screenshot(path='shots/c2.png');OK('진짜 주문 안내 창','진짜 주문' in g.inner_text('#qkd'),g.inner_text('#qkd')[:80]);g.tap('#qkd [data-x=yes]');g.wait_for_timeout(2500)
    OK('동의하면 켜짐','포지션 없음' in g.inner_text('#qk .a') and g.locator('#qk [data-k=buy][data-n="1"]').is_enabled(),g.inner_text('#qk .a'))
    # c. 없는 종목으로 바꿨다가 돌아오기
    g.evaluate("document.querySelector('#syms button[data-k=NEAR],#syms button[data-s=NEAR]')?.click()");g.wait_for_timeout(300)
    if 'NEAR' not in g.inner_text('#nm'):g.get_by_text('NEAR',exact=True).first.tap()
    g.wait_for_timeout(2500);OK('거래 못 하는 종목: 안내만 하고 버튼은 막힘','거래할 수 없는 종목' in g.inner_text('#qk .a') and g.locator('#qk [data-k=buy][data-n="1"]').is_disabled(),g.inner_text('#qk .a'))
    g.get_by_text('ZEC',exact=True).first.tap();g.wait_for_timeout(3000);OK('돌아오면 다시 됨','포지션 없음' in g.inner_text('#qk .a') and g.locator('#qk [data-k=buy][data-n="1"]').is_enabled(),g.inner_text('#qk .a'))
    # 끄기: 설정 창에서
    g.tap('#qk .ex');g.wait_for_timeout(400);g.screenshot(path='shots/c3.png');g.tap('#qkd [data-x=off]');g.wait_for_timeout(600);n1=len(w.b['calls']);g.wait_for_timeout(4000)
    k=[m for m,_ in w.b['calls'][n1:] if m!='v2/account.position'];OK('끄면 버튼이 사라지고 주문 쪽 요청도 멈춤',g.locator('#qk').is_hidden() and not k and g.evaluate("localStorage.tron")=='0',k)
    OK('a 오류 없음',not E,E[:4]);b.close()
    # b. 연결 없음
    w=World();b,c,g,E=go(pw,w,who=());OK('연결이 없으면 연결하라고 안내','연결이 필요해요' in g.inner_text('#qk .a'),g.inner_text('#qk .a'));g.tap('#qk .a>span');g.wait_for_timeout(500);g.tap('#qkd [data-x=keys]');g.wait_for_timeout(1500);OK('거래소 연결 창으로 이어짐',g.locator('#psd').is_visible() and '바이낸스' in g.inner_text('#psd'),'');OK('b 오류 없음',not E,E[:4]);b.close()
    # d. 둘 다 연결, 거래소 바꾸기
    w=World();b,c,g,E=go(pw,w,who=('b','o'));OK('기본은 바이낸스',g.inner_text('#qk .ex')=='바이낸스' and '$1,000' in g.inner_text('#qk .z'));g.tap('#qk .ex');g.wait_for_timeout(400);g.tap('#qkd [data-v=o]');g.wait_for_timeout(2500);g.tap('#qkd [data-x=no]');g.wait_for_timeout(1500)
    OK('OKX로 바꾸면 OKX 잔고로',g.inner_text('#qk .ex')=='OKX' and '$2,000' in g.inner_text('#qk .z'),g.inner_text('#qk .z'));n=len(w.b['calls']);g.tap('#qk [data-m="1"]');g.tap('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(1800)
    OK('주문은 고른 거래소(OKX)로만 감',len(w.o['ord'])==1 and not [1 for m,_ in w.b['calls'][n:] if m=='order.place'] and not w.b['ord'],(w.o['ord'],w.b['ord']))
    g.reload();g.wait_for_timeout(4000);OK('다시 켜도 OKX 그대로, 포지션도 그대로',g.inner_text('#qk .ex')=='OKX' and '롱 1개' in g.inner_text('#qk .a'),g.inner_text('#qk .a'));OK('d 오류 없음',not E,E[:4]);b.close()
    # e. PC: 마우스로 끌기
    w=World();b,c,g,E=go(pw,w,vp=(1400,860),pc=True);g.click('#qk [data-m="1"]');g.click('#qk [data-k=sell][data-n="2"]');g.wait_for_timeout(1800);OK('PC 시장가 숏 2개','숏 2개' in g.inner_text('#qk .cd').replace('\n',' '),g.inner_text('#qk .cd'))
    a=g.evaluate("(()=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,7)==='new')r.push(y);return r})()");bb=g.locator('#c').bounding_box();y=bb['y']+(a[0]+a[-1])/2;g.mouse.move(400,y);g.wait_for_timeout(200);g.mouse.down();
    for i in range(1,12):g.mouse.move(400,y+i*8);g.wait_for_timeout(16)
    g.wait_for_timeout(200);g.screenshot(path='shots/p1.png');g.mouse.up();g.wait_for_timeout(400);OK('PC 숏: 아래로 끌면 익절','익절' in g.inner_text('#qo .c p'),g.inner_text('#qo .c'));g.click('#qo [data-y="1"]');g.wait_for_timeout(1300);a=list(w.b['alg'].values());OK('PC 익절 걸림(숏이라 매수로 정리)',len(a)==1 and a[0]['side']=='BUY' and a[0]['type']=='TAKE_PROFIT_MARKET',a)
    g.mouse.move(700,300);g.wait_for_timeout(3300);g.screenshot(path='shots/p2.png');OK('e 오류 없음',not E,E[:4]);b.close()
    # g. 막 누르기: 가격을 흔들면서 아무 버튼이나 200번. 10개를 넘지 않는지, 오류가 없는지
    w=World();b,c,g,E=go(pw,w);random.seed(7);mx=0;S=['#qk [data-k=buy][data-n="1"]','#qk [data-k=buy][data-n="2"]','#qk [data-k=buy][data-n="3"]','#qk [data-k=sell][data-n="1"]','#qk [data-k=sell][data-n="2"]','#qk [data-k=sell][data-n="3"]','#qk [data-k=cancel]','#qk [data-k=half]','#qk [data-k=all]','#qk [data-k=close]','#qk [data-m="1"]','#qk [data-m=""]']
    for i in range(200):
        s=random.choice(S)
        try:g.locator(s).tap(timeout=300,force=True)
        except Exception:pass
        if random.random()<.4:w.feed(w.px+random.uniform(-1.5,1.5))
        g.wait_for_timeout(random.choice([30,120,400,1100]));x=w.b['pos'].get('ZECUSDT');mx=max(mx,abs(x['a']*x['e']) if x else 0)
    g.wait_for_timeout(1500);OK('막 눌러도 10개(5000달러어치)를 안 넘음',mx<=5000*1.02,mx);OK('막 눌러도 화면 오류 없음',not E,E[:4]);print('   최대',round(mx),'주문 수',len(w.b['ord']));b.close()
print('결과',OKN)
