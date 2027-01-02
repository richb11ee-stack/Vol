# 바이낸스: 폰에서 주문 흐름 전부
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve();w=World();B=w.b
with sync_playwright() as pw:
    b,c,g,E=go(pw,w);cd=c.new_cdp_session(g)
    R=lambda:g.inner_text('#qk .a').replace('\n',' ');Z=lambda:g.inner_text('#qk .z').replace('\n',' ');SAY=lambda:g.inner_text('#qk .t')
    Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    def T(k,n=None,wt=900):Bn(k,n).tap(timeout=4000);g.wait_for_timeout(wt)
    def feed(p,wt=1400):w.feed(p);g.wait_for_timeout(wt)
    def yof(k):
        a=g.evaluate("k=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,14)===k)r.push(y);return r}",k);bb=g.locator('#c').bounding_box();return bb['y']+(a[0]+a[-1])/2 if a else None
    def drag(k,dy,x=150,n=14):
        y=yof(k);P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x,'y':y}])
        for i in range(1,n+1):P('touchMove',[{'x':x,'y':y+dy*i/n}]);g.wait_for_timeout(16)
        g.wait_for_timeout(200);return lambda:(P('touchEnd',[]),g.wait_for_timeout(400))
    last=lambda:list(B['ord'].values())[-1]
    p=w.px
    OK('첫 화면: 시드 1000, 1개 크기 500(100 x 5배), 실제 배수 20배(거래소라는 말 없이)','$1,000' in Z() and '1개 $25' in Z() and '20배' in Z() and '거래소' not in Z() and '증거금' not in Z(),Z())
    T('buy',1);o=last();OK('틱 롱 1개: 물량 = 시드 1/10 x 5배, 맨 앞 호가',abs(float(o['origQty'])*p-500)<1 and o['type']=='LIMIT' and float(o['price'])==p,o)
    OK('걸어 둠 표시, 취소 켜짐, 반대쪽(숏) 막힘','주문 걸어 둠' in R() and Bn('cancel').is_enabled() and Bn('sell',1).is_disabled(),R())
    g.screenshot(path='shots/b1.png')
    T('cancel');g.wait_for_timeout(900);OK('주문 취소',o['status']=='CANCELED' and Bn('cancel').is_disabled() and '포지션 없음' in R(),(o['status'],R()))
    n=len(B['ord']);Bn('buy',1).evaluate("b=>{b.click();b.click();b.click()}");g.wait_for_timeout(1100);OK('빠르게 세 번 눌러도 주문은 한 번',len(B['ord'])==n+1,len(B['ord'])-n)
    feed(p-.5);OK('체결되면 롱 1개',B['pos'].get('ZECUSDT') and '롱 1개' in R(),R())
    g.tap('#qk [data-m="1"]');g.wait_for_timeout(300);T('buy',2,1300);o=last();OK('시장가 롱 2개: 바로 체결, 물량 2배',o['type']=='MARKET' and o['status']=='FILLED' and abs(float(o['origQty'])*w.px-1000)<3 and '롱 3개' in R(),(o,R()))
    OK('숏 버튼이 롱정리로 바뀜','롱정리' in Bn('sell',1).inner_text(),Bn('sell',1).inner_text())
    g.tap('#qk [data-m=""]');g.wait_for_timeout(300);T('sell',1);o=last();OK('틱 롱정리 1개: 줄이기 전용',o['reduceOnly'] and o['side']=='SELL' and abs(float(o['origQty'])-B['pos']['ZECUSDT']['a']/3)<.002,o)
    feed(w.px+.6);OK('정리 체결 뒤 롱 2개','롱 2개' in R(),R())
    for k in(2,2,2):T('buy',k);feed(w.px-.4,900)
    g.wait_for_timeout(900)
    OK('1·1·2·2·2 = 8개까지',abs(B['pos']['ZECUSDT']['a']*B['pos']['ZECUSDT']['e']-4000)<40 and '롱 8개' in R(),(B['pos'],R()))
    OK('3개 버튼은 초과로 막힘(8+3>10), 2개는 됨',Bn('buy',3).is_disabled() and '초과' in Bn('buy',3).inner_text() and Bn('buy',2).is_enabled(),Bn('buy',3).inner_text())
    g.screenshot(path='shots/b2.png')
    # 익절·손절 끌기
    up=drag('new',-110);g.screenshot(path='shots/b3.png');up();OK('끌면 확인 창',g.locator('#qo .c').is_visible() and '익절' in g.inner_text('#qo .c p'),g.inner_text('#qo .c'))
    g.screenshot(path='shots/b4.png');g.tap('#qo [data-y="1"]');g.wait_for_timeout(1300);a=list(B['alg'].values());OK('익절 걸림(TAKE_PROFIT_MARKET, 전부 정리)',len(a)==1 and a[0]['type']=='TAKE_PROFIT_MARKET' and a[0]['side']=='SELL' and float(a[0]['triggerPrice'])>w.px,a)
    up=drag('new',90);up();g.tap('#qo [data-y="1"]');g.wait_for_timeout(1300);a=list(B['alg'].values());OK('손절 걸림(STOP_MARKET)',len(a)==2 and a[1]['type']=='STOP_MARKET' and float(a[1]['triggerPrice'])<w.px,a)
    g.wait_for_timeout(3200);g.screenshot(path='shots/b5.png')
    t0=float(a[0]['triggerPrice']);up=drag('tp',-40);up();g.tap('#qo [data-y="1"]');g.wait_for_timeout(1500);a=[x for x in B['alg'].values() if x['type'][0]=='T'];OK('익절 줄을 끌어 옮기면 하나만 새 가격으로',len(a)==1 and float(a[0]['triggerPrice'])>t0 and len(B['alg'])==2,B['alg'])
    # 손절 지우기: 줄을 톡 누르고 ✕ 두 번
    y=yof('sl');g.touchscreen.tap(150,y);g.wait_for_timeout(300);g.tap('#qo [data-c=sl]');g.wait_for_timeout(300);g.tap('#qo [data-c=sl]');g.wait_for_timeout(1300);OK('손절 지우기',len(B['alg'])==1 and list(B['alg'].values())[0]['type'][0]=='T',B['alg'])
    up=drag('new',90);up();g.tap('#qo [data-y="1"]');g.wait_for_timeout(1300)
    feed(float(a[0]['triggerPrice'])+.5,2600);OK('익절에 닿으면 전부 정리되고 남은 손절도 지워짐','ZECUSDT' not in B['pos'] and not B['alg'] and '포지션 없음' in R(),(B['pos'],B['alg'],R()))
    OK('잔고가 늘어남',B['bal']>1000,B['bal'])
    # 시장가 정리(두 번 눌러야)
    g.tap('#qk [data-m="1"]');T('sell',1,1300);OK('시장가 숏 1개','숏' in R() and B['pos']['ZECUSDT']['a']<0,R())
    T('close',None,400);OK('시장가 정리는 한 번 누르면 안 나감','ZECUSDT' in B['pos'] and '한 번 더' in Bn('close').inner_text(),Bn('close').inner_text())
    T('close',None,1500);OK('두 번째에 전부 정리','ZECUSDT' not in B['pos'],B['pos'])
    g.tap('#qk [data-m=""]')
    # 반 정리, 전부 정리(틱)
    g.tap('#qk [data-m="1"]');T('buy',2,1300);g.tap('#qk [data-m=""]');g.wait_for_timeout(200);n7=len(B['ord']);T('half',None,400);OK('반 정리도 한 번 누르면 안 나가고 한 번 더가 뜸',len(B['ord'])==n7 and '한 번 더' in Bn('half').inner_text(),(len(B['ord'])-n7,Bn('half').inner_text()));g.wait_for_timeout(3300);OK('3초 지나면 반 정리로 돌아가고 주문은 안 나감',len(B['ord'])==n7 and '반 정리' in Bn('half').inner_text(),Bn('half').inner_text());T('half',None,300);T('half');o=last();OK('반 정리: 두 번 누르면 절반을 틱으로',o['reduceOnly'] and abs(float(o['origQty'])-B['pos']['ZECUSDT']['a']/2)<.002,o);OK('정리 주문이 걸려 있으면 반/전부 정리 막힘',Bn('half').is_disabled() and Bn('all').is_disabled())
    T('cancel');g.wait_for_timeout(900);n9=len(B['ord']);T('all',None,400);OK('전부 정리는 한 번 누르면 안 나가고 한 번 더가 뜸',len(B['ord'])==n9 and '한 번 더' in Bn('all').inner_text() and '한 번 더' not in Bn('close').inner_text(),Bn('all').inner_text());x=[e.get_attribute('data-k') for e in g.locator('#qk .e button').all()];OK('버튼 순서: 주문 취소, 반 정리, 시장가 정리, 전부 정리',x==['cancel','half','close','all'],x);g.wait_for_timeout(3300);OK('3초 지나면 확인이 풀림','한 번 더' not in Bn('all').inner_text() and len(B['ord'])==n9);T('all',None,300);T('all');o=last();OK('전부 정리: 두 번 누르면 전량을 틱으로',abs(float(o['origQty'])-B['pos']['ZECUSDT']['a'])<.0015,o);feed(w.px+.5);OK('체결 뒤 포지션 없음','포지션 없음' in R(),R())
    # 레버리지
    g.tap('#qk .lv');g.wait_for_timeout(300);g.screenshot(path='shots/b6.png');g.tap('#qkd [data-l="10"]');g.tap('#qkd [data-x=ok]');g.wait_for_timeout(1500);OK('레버리지 10배: 물량 계산이 바뀌고, 바이낸스는 앱에서 맞추라고 안내','1개 $50' in Z() and '20배' in Z() and '바이낸스 앱에서' in SAY(),(Z(),SAY()))
    T('buy',1);o=last();OK('10배면 1개 = 1000달러어치',abs(float(o['origQty'])*w.px-1000)<2,o);T('cancel')
    g.wait_for_timeout(900);g.tap('#qk .lv');g.wait_for_timeout(300);g.tap('#qkd [data-l="5"]');g.tap('#qkd [data-x=ok]');g.wait_for_timeout(1500)
    # 오류
    B['fail']=('order.place',-2015,'Invalid API-key, IP, or permissions for action, request ip: 1.2.3.4');T('buy',1);OK('거래 권한이 없으면 알기 쉬운 안내','선물 거래 권한' in SAY() and '1.2.3.4' in SAY() and len(B['pos'])==0,SAY());B['fail']=None;g.wait_for_timeout(1200)
    B['fail']=('order.place',-2019,'Margin is insufficient.');T('buy',1);OK('증거금 부족 안내','증거금이 부족' in SAY(),SAY());B['fail']=None;g.wait_for_timeout(1200)
    n=len([1 for m,_ in B['calls'] if m=='order.place']);B['mute']=True;Bn('buy',1).tap();g.wait_for_timeout(9000);B['mute']=False;t0=time.time()
    for i in range(40):
        g.wait_for_timeout(500)
        if '확인이 안 돼요' in SAY():break
    m=[1 for m_,q in B['calls'] if m_=='order.place'];OK('답이 없어도 주문을 다시 보내지 않음(1번만)',len(m)==n+1,len(m)-n);OK('확인 안 됨 안내가 20초 안에 뜸','확인이 안 돼요' in SAY() and time.time()-t0<14,(SAY(),time.time()-t0))
    g.wait_for_timeout(2500);OK('확인 안 된 주문은 걸어 둠으로 남고 취소할 수 있음','주문 걸어 둠' in R() and Bn('cancel').is_enabled(),R());T('cancel');g.wait_for_timeout(1200);OK('취소하면 정상으로 돌아옴','포지션 없음' in R() and Bn('buy',1).is_enabled(),R())
    # 종목 바꾸기: 없는 종목
    OK('오류 없음',not E,E);print(E[:5])
    b.close()
print('결과',OKN)
