# 연습 주문 끝까지: 물량 계산, 막기, 익절·손절 닿음, 종목 바꾸기, 껐을 때 표시 없음
from qk2 import *
def OK(n,v,x=''):print('맞음  ' if v else '★안됨 ',n,'' if v else x,flush=True)
with sync_playwright() as pw:
    b=pw.chromium.launch();c,g,f,E=go(b,{'width':375,'height':812},'index.html',device_scale_factor=2,has_touch=True,is_mobile=True);cd=c.new_cdp_session(g)
    f.tap('#qb');g.wait_for_timeout(1500);J=lambda:f.evaluate("JSON.parse(localStorage.qkpaper||'{\"pos\":{},\"ord\":[],\"alg\":[]}')");R=lambda:f.inner_text('#qk .a').replace('\n',' ');B=lambda k,n=None:f.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    def feed(p,w_=1500):
        PX['ZEC'][0]=round(p,2)
        for w in WS[-1:]:w.send(json.dumps({'data':{'e':'aggTrade','E':1,'s':'ZECUSDT','p':f'{p:.2f}','T':f.evaluate('Date.now()')}}))
        g.wait_for_timeout(w_)
    def T(k,n=None,w=700):B(k,n).tap(timeout=4000);g.wait_for_timeout(w)
    p=PX['ZEC'][0];h0=f.locator('#c').bounding_box();T('buy',1);o=J()['ord'][-1];OK('롱 1개 물량 = 시드 1/10 x 5배',abs(float(o['origQty'])*p-500)<1 and o['price']==f'{p:.3f}'.rstrip('0') or abs(float(o['price'])-p)<.01,o);OK('취소 버튼 켜짐',B('cancel').is_enabled());OK('체결 전엔 틱매도 막힘',B('sell',1).is_disabled())
    T('cancel');g.wait_for_timeout(900);OK('주문 취소',J()['ord'][-1]['status']=='CANCELED' and B('cancel').is_disabled())
    n=len(J()['ord']);B('buy',1).evaluate("b=>{b.click();b.click();b.click()}");g.wait_for_timeout(900);OK('빠르게 세 번 눌러도 한 번',len(J()['ord'])==n+1,len(J()['ord'])-n);feed(p-.5);OK('체결',abs(J()['pos']['ZECUSDT']['a']-.616)<.002,J()['pos']);OK('롱 1개 표시','롱 1개' in R(),R())
    q=p-.5
    for k in(1,2,2,2,2):T('buy',k);q-=1;feed(q)
    OK('10개까지 탐','롱 10개' in R(),R());OK('10개 넘게는 막힘',B('buy',1).is_disabled() and B('buy',2).is_disabled());OK('막대 다 참',f.evaluate("[...document.querySelectorAll('#qk .s i')].every(e=>e.children[0].style.width==='100%')"))
    a0=J()['pos']['ZECUSDT']['a'];T('sell',2);o=J()['ord'][-1];OK('틱매도 2개 = 1/5 정리, 줄이기 전용',o['reduceOnly'] and abs(float(o['origQty'])/a0-.2)<.005,o);feed(q+1);OK('8개 남음','롱 8개' in R(),R());T('half');feed(q+2);OK('반 덜기 4개','롱 4개' in R(),R())
    o0=f.evaluate("window.V?0:0");up=drag(f,cd,'new',4,dx=90);up();OK('줄 위에서 옆으로 밀면 차트가 움직임(익절 안 걸림)',f.locator('#qo .c').is_hidden() and f.evaluate("QK.grip.hit(-99,1)")=='');f.tap('#now');g.wait_for_timeout(300)
    up=drag(f,cd,'new',-60,hold=True);OK('꾹 누른 뒤 끌어도 줄이 끌림',f.evaluate("QK.grip.hit(0,900)")!='' and f.locator('#tip').is_hidden());up();OK('확인 창 뜸',f.locator('#qo .c').is_visible());f.tap('#qo [data-y="0"]');g.wait_for_timeout(300)
    up=drag(f,cd,'#qo .h',-60);up();OK('익절 확인 창','익절' in f.inner_text('#qo .c') and '+$' in f.inner_text('#qo .c'),f.inner_text('#qo .c'));f.tap('#qo [data-y="0"]');g.wait_for_timeout(300);OK('취소하면 안 걸림',not J()['alg'])
    up=drag(f,cd,'#qo .h',-60);up();f.tap('#qo [data-y="1"]');g.wait_for_timeout(900);up=drag(f,cd,'#qo .h',50);up();f.tap('#qo [data-y="1"]');g.wait_for_timeout(900);A=J()['alg'];OK('익절과 손절 둘 다',sorted(x['type'] for x in A)==['STOP_MARKET','TAKE_PROFIT_MARKET'],A);tp=[float(x['triggerPrice']) for x in A if x['type'][0]=='T'][0];sl=[float(x['triggerPrice']) for x in A if x['type'][0]=='S'][0]
    e=J()['pos']['ZECUSDT'];g.touchscreen.tap(200,yof(f,'tp'));g.wait_for_timeout(300);OK('익절 줄 톡 누르면 이름표와 ✕',f.locator('#qo .p[data-d=tp]').is_visible());t=f.inner_text('#qo .p[data-d=tp]');OK('예상 이익 금액',f"{(tp-e['e'])*e['a']:.2f}" in t,(t,(tp-e['e'])*e['a']))
    up=drag(f,cd,'#qo .p[data-d=sl]',-14);up();f.tap('#qo [data-y="1"]');g.wait_for_timeout(900);A=J()['alg'];s2=[float(x['triggerPrice']) for x in A if x['type'][0]=='S'];OK('손절 끌어서 옮김(하나만)',len(s2)==1 and s2[0]>sl,(sl,s2))
    f.tap('#qb');g.wait_for_timeout(500);OK('끄면 표시 없음',f.evaluate("[...document.querySelectorAll('#qo .p')].every(e=>e.hidden)&&document.querySelector('#qk').hidden"));g.screenshot(path='tp_5.png');f.tap('#qb');g.wait_for_timeout(1200)
    feed(tp+.3,2600);OK('익절 닿으면 전부 정리','ZECUSDT' not in J()['pos'],J()['pos']);OK('남은 손절도 지워짐',not J()['alg'],J()['alg']);bal=J()['bal'];OK('돈이 늘어남',bal>1000,bal)
    T('sell',1);feed(PX['ZEC'][0]+.5);OK('숏 1개','숏 1개' in R(),R());OK('숏이면 틱매수가 정리','정리' in B('buy',1).inner_text());B('close').tap();g.wait_for_timeout(200);OK('한 번으론 안 나감','ZECUSDT' in J()['pos']);B('close').tap();g.wait_for_timeout(900);OK('두 번 누르면 시장가 정리','ZECUSDT' not in J()['pos'])
    T('sell',2);feed(PX['ZEC'][0]+.5);T('all');o=J()['ord'][-1];OK('전부 정리 = 틱으로 걸기, 줄이기 전용',o['type']=='LIMIT' and o['reduceOnly'] and o['status']=='NEW' and o['side']=='BUY' and 'ZECUSDT' in J()['pos'],o);OK('걸린 뒤 또 못 누름',B('all').is_disabled() and B('half').is_disabled());feed(PX['ZEC'][0]-.6);OK('체결되면 다 정리','ZECUSDT' not in J()['pos'],J()['pos'])
    T('buy',1);feed(PX['ZEC'][0]-.5);f.evaluate("[...document.querySelectorAll('#syms button')].find(b=>b.textContent.includes('BTC')).click()");g.wait_for_timeout(2500);OK('종목 바꾸면 그 종목 것만','1개 $' in R() and yof(f,'new') is None,R());T('buy',2);o=J()['ord'][-1];OK('BTC로 나감',o['symbol']=='BTCUSDT',o)
    OK('버튼 자리 안 흔들림',f.locator('#c').bounding_box()==h0);OK('실제 주문 서버에 안 붙음',not any('ws-fapi' in w.url for w in WS));f.tap('#qk .m');g.wait_for_timeout(300);OK('키 넣는 칸 없음',f.locator('#q1').count()==0 and '연습' in f.inner_text('#qkd'));f.tap('#qkd [data-x=zero]');g.wait_for_timeout(1200);OK('처음부터 다시','시드 $1,000' in R(),R());OK('오류 없음',not E,E);b.close()
