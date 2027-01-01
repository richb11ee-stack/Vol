# 단타 탭의 "지금 크게 움직이는 종목"에서 바로 주문(폰)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
def app(pw,w,ls):
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U+'manifest.json');g.evaluate("([L])=>{for(const k in L)localStorage[k]=L[k]}",[ls]);g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'index.html');g.wait_for_timeout(5000);g.get_by_text('단타',exact=True).last.tap();g.wait_for_timeout(2500);return b,c,g,E
with sync_playwright() as pw:
    w=World();w.multi=True;B=w.b;b,c,g,E=app(pw,w,dict(tron='0'))
    OK('주문 버튼을 꺼 둔 사람에게는 카드에 주문 단추가 안 보임',len(g.locator('.om').all())>=3 and not g.locator('.om .ob').all(),len(g.locator('.om').all()));OK('오류 없음(꺼짐)',not E,E[:3]);b.close()
    w=World();w.multi=True;B=w.b;b,c,g,E=app(pw,w,dict(tron='1',trok='1'));TX=lambda s:g.inner_text(s).replace('\n',' ');NP=lambda:[p for m,p in B['calls'] if m=='order.place']
    OK('켜 둔 사람에게는 카드마다 주문 단추',len(g.locator('.om .ob').all())==len(g.locator('.om').all())>=3,len(g.locator('.om .ob').all()));OK('처음에는 주문 칸이 안 보이고 주문 코드도 안 불러옴',g.locator('#qd').is_hidden() and g.evaluate("!window.TR"))
    g.locator('.om[data-s=ZEC] .ob').tap();g.wait_for_timeout(3000)
    OK('주문을 누르면 차트로 안 넘어가고 주문 칸이 뜸',g.locator('#qd').is_visible() and g.locator('#liq').is_hidden() and 'ZEC' in TX('#qh') and '8' in TX('#qh span'),TX('#qh'))
    bb=g.locator('#qd').bounding_box();tb=g.locator('#tabs').bounding_box();OK('주문 칸이 탭 줄 바로 위에 붙음',abs(bb['y']+bb['height']-tb['y'])<1.5 and bb['x']==0 and bb['width']==375,(bb,tb))
    OK('잔고와 1개 금액을 읽어 옴','$1,000' in TX('#qk .z') and ('$100' in TX('#qk .z') or '1개 $500' in TX('#qk .z')) and g.locator('#qk [data-k=buy][data-n="1"]').is_enabled(),TX('#qk'))
    OK('고른 카드가 표시됨',g.locator('.om[data-s=ZEC]').get_attribute('class').find('ord')>=0 and 'on' in g.locator('.om[data-s=ZEC] .ob').get_attribute('class'))
    g.tap('#qk [data-m="1"]');g.tap('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(1800);p=NP();OK('시장가 롱 1개가 ZEC로 나감',len(p)==1 and p[0]['symbol']=='ZECUSDT' and p[0]['type']=='MARKET' and abs(float(p[0]['quantity'])*w.px-500)<2,p);OK('포지션이 주문 칸에 뜸','롱 1개' in TX('#qk .a'),TX('#qk .a'))
    # 다른 종목으로
    g.locator('.om[data-s=BTC] .ob').tap();g.wait_for_timeout(2600);OK('다른 카드의 주문을 누르면 그 종목으로 바뀜','BTC' in TX('#qh') and '포지션 없음' in TX('#qk .a'),(TX('#qh'),TX('#qk .a')))
    g.tap('#qk [data-k=sell][data-n="1"]');g.wait_for_timeout(1800);p=NP();OK('시장가 숏 1개가 BTC로 나감(물량도 BTC 가격 기준)',len(p)==2 and p[1]['symbol']=='BTCUSDT' and p[1]['side']=='SELL' and abs(float(p[1]['quantity'])*w.px*60.6-500)<40,p[1])
    # 틱 주문을 걸어 두고 차트 탭으로: 같은 주문이 큰 차트에서도 보이고 거기서 취소
    g.locator('.om[data-s=ZEC] .ob').tap();g.wait_for_timeout(2400);g.tap('#qk [data-m=""]');g.tap('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(1500);OK('ZEC 틱 롱 걸어 둠','주문 취소 1' in TX('#qk .e'),TX('#qk .e'))
    g.tap('#qh [data-q=c]');g.wait_for_timeout(6500);fr=[f for f in g.frames if 'btc.html' in f.url];OK('차트 단추: 그 종목 큰 차트로 가고 주문 칸은 숨음',len(fr)==1 and g.locator('#qd').is_hidden() and 'ZEC' in fr[0].inner_text('#nm'),[f.url for f in g.frames])
    f=fr[0];g.wait_for_timeout(1500);OK('큰 차트에서도 같은 포지션과 걸어 둔 주문이 보임','롱 1개' in f.inner_text('#qk .a') and '주문 취소 1' in f.inner_text('#qk .e'),f.inner_text('#qk'))
    f.locator('#qk [data-k=cancel]').tap();g.wait_for_timeout(1500);OK('큰 차트에서 취소',not [o for o in B['ord'].values() if o['status']=='NEW'])
    g.get_by_text('단타',exact=True).last.tap();g.wait_for_timeout(2600);OK('단타 탭으로 돌아오면 주문 칸이 다시 뜨고 취소된 것이 반영됨',g.locator('#qd').is_visible() and '주문 취소 1' not in TX('#qk .e') and '롱 1개' in TX('#qk .a'),TX('#qk'))
    st=g.evaluate("JSON.parse(localStorage['trd-b']).open.length");OK('적어 둔 주문 목록이 두 화면에서 어긋나지 않음',st==0,st)
    g.tap('#qk [data-m="1"]');g.tap('#qk [data-k=close]');g.wait_for_timeout(300);g.tap('#qk [data-k=close]');g.wait_for_timeout(1800);OK('시장가 정리(두 번)','ZECUSDT' not in B['pos'],B['pos'])
    g.get_by_text('거래량',exact=True).last.tap();g.wait_for_timeout(800);n=len(B['calls']);g.wait_for_timeout(3500);k=[m for m,_ in B['calls'][n:] if m!='v2/account.position'];OK('다른 탭으로 가면 주문 칸이 숨고 거래소 요청도 멈춤',g.locator('#qd').is_hidden() and not k,k)
    g.get_by_text('단타',exact=True).last.tap();g.wait_for_timeout(1500);g.tap('#qh [data-q=x]');g.wait_for_timeout(500);OK('✕를 누르면 닫힘',g.locator('#qd').is_hidden() and not g.locator('.om.ord').all())
    g.locator('.om[data-s=ETH]').tap(position={'x':60,'y':60});g.wait_for_timeout(2500);OK('카드의 다른 곳을 누르면 전처럼 큰 차트로',g.locator('#liq').is_visible())
    OK('오류 없음',not E,E[:4]);b.close()
print('결과',OKN)
