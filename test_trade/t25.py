# 빠른 주문(처음부터 켜져 있음, 주문 설정에서 끌 수 있음): 숫자 버튼은 손가락이 닿는 순간 나가고, 주문이 가는 동안 더 누른 것은 이어서 나감. 끄면 예전과 똑같음
import sys,os,statistics as st;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
HOOK="""()=>{window.__r=[];let c={};const q=document.getElementById('qk');for(const n of['pointerdown','pointerup','click'])q.addEventListener(n,e=>{if(e.target.closest('[data-k=buy],[data-k=sell]'))c[n]=performance.now()},true);const S=WebSocket.prototype.send;WebSocket.prototype.send=function(m){if(c.pointerdown&&typeof m==='string'&&m.includes('order.place')){c.send=performance.now();__r.push(c);c={}}return S.apply(this,arguments)}}"""
with sync_playwright() as pw:
    def kit(ls=None):
        w=World();b,c,g,E=go(pw,w,ls=ls);cd=c.new_cdp_session(g);B=w.b
        Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
        def xy(k,n=None):
            r=Bn(k,n).bounding_box();return r['x']+r['width']/2,r['y']+r['height']/2
        P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q})
        NP=lambda:[p for m,p in B['calls'] if m=='order.place'] if B['calls'] else list(B['ord'].values())
        return w,b,c,g,E,B,Bn,xy,P
    N=lambda B:len(B['ord'])
    # ---- 1) 꺼 둠(기본): 전과 같음 ----
    w,b,c,g,E,B,Bn,xy,P=kit(dict(trquick='0'));x,y=xy('buy',1)
    OK('꺼 둠: ⚡ 표시가 없음',g.locator('#qk .qz').count()==0)
    P('touchStart',[{'x':x,'y':y}]);g.wait_for_timeout(500);OK('꺼 둠: 손가락이 닿기만 해서는 주문이 안 나감',N(B)==0,N(B));P('touchEnd',[]);g.wait_for_timeout(900);OK('꺼 둠: 떼면 주문 1개',N(B)==1,N(B))
    Bn('cancel').tap();g.wait_for_timeout(1500);B['lag']=.5;n0=N(B)
    g.evaluate("()=>{const b=document.querySelector('#qk [data-k=buy][data-n=\"1\"]');b.click();setTimeout(()=>b.click(),250)}");g.wait_for_timeout(2500);OK('꺼 둠: 주문이 가는 동안 또 누른 것은 전처럼 버림(1개만)',N(B)==n0+1,N(B)-n0);B['lag']=0
    OK('꺼 둠: 오류 없음',not E,E[:3]);b.close()
    # ---- 2) 켬 ----
    w,b,c,g,E,B,Bn,xy,P=kit();OK('아무것도 안 건드린 처음 상태에서 빠른 주문이 켜져 있음(⚡ 표시)',g.evaluate("localStorage.trquick||''")=='' and g.locator('#qk .qz').is_visible())
    g.tap('#qk .ex');g.wait_for_timeout(500);t=g.inner_text('#qkd');OK('주문 설정에 "빠른 주문 켜짐" 단추와 설명이 있음','빠른 주문 켜짐' in t and '닿는 순간' in t and '스치기만' in t,t[-260:])
    g.tap('#qkd [data-x=quick]');g.wait_for_timeout(600);OK('누르면 꺼지고 저장됨(⚡ 없어짐)',g.evaluate("localStorage.trquick")=='0' and '빠른 주문을 껐어요' in g.inner_text('#qk .t') and g.locator('#qk .qz').count()==0,g.inner_text('#qk .t'))
    g.tap('#qk .ex');g.wait_for_timeout(400);OK('다시 열면 꺼짐으로 보임','빠른 주문 꺼짐' in g.inner_text('#qkd'));g.tap('#qkd [data-x=quick]');g.wait_for_timeout(600);OK('다시 누르면 켜짐',g.evaluate("localStorage.trquick")=='1' and g.locator('#qk .qz').is_visible());g.wait_for_timeout(2800)
    g.evaluate(HOOK);x,y=xy('buy',1)
    OK('켬: 작은 ⚡ 표시가 보이고 손가락을 안 받음',g.locator('#qk .qz').is_visible() and g.evaluate("getComputedStyle(document.querySelector('#qk .qz')).pointerEvents")=='none');g.screenshot(path='/tmp/quick_on.png')
    P('touchStart',[{'x':x,'y':y}]);g.wait_for_timeout(400);OK('켬: 손가락이 닿는 순간 주문 1개(떼기 전)',N(B)==1,N(B));g.wait_for_timeout(1200);P('touchEnd',[]);g.wait_for_timeout(900);OK('켬: 오래 대고 있다가 떼도 주문이 더 안 나감(1개 그대로)',N(B)==1,N(B))
    r=g.evaluate("__r");OK('켬: 닿음→주문 나감이 5ms 안',r and r[0]['send']-r[0]['pointerdown']<5,r and round(r[0]['send']-r[0]['pointerdown'],2));print('   닿음→주문 나감 ms',[round(q['send']-q['pointerdown'],2) for q in r])
    Bn('cancel').tap();g.wait_for_timeout(1500);n0=N(B);Bn('buy',1).tap();g.wait_for_timeout(1200);OK('켬: 보통으로 톡 눌러도 1개만(닿을 때 나가고 클릭은 버림)',N(B)==n0+1,N(B)-n0)
    Bn('cancel').tap();g.wait_for_timeout(1500);n0=N(B);g.evaluate("()=>{const b=document.querySelector('#qk [data-k=buy][data-n=\"1\"]');b.click();b.click();b.click()}");g.wait_for_timeout(1300);OK('켬: 한순간에 세 번 들어온 것은 1개만(같은 누름)',N(B)==n0+1,N(B)-n0)
    # 정리 버튼은 닿는 순간 안 나감, 두 번 눌러야
    w.feed(w.px-.5);g.wait_for_timeout(1600);OK('체결돼서 롱 1개','롱 1개' in g.inner_text('#qk .a'),g.inner_text('#qk .a'))
    n0=N(B)
    for k in('half','close','all'):
        x2,y2=xy(k);P('touchStart',[{'x':x2,'y':y2}]);g.wait_for_timeout(300);a=N(B);P('touchEnd',[]);g.wait_for_timeout(500);OK(f'켬: {k} 버튼은 닿아도, 한 번 눌러도 주문이 안 나감',a==n0 and N(B)==n0 and '한 번 더' in Bn(k).inner_text(),(a-n0,N(B)-n0,Bn(k).inner_text()));g.wait_for_timeout(3200)
    x3,y3=xy('cancel');P('touchStart',[{'x':x3,'y':y3}]);g.wait_for_timeout(300);P('touchEnd',[]);g.wait_for_timeout(600)
    # 가는 동안 더 누른 것
    DN="""(L)=>{for(const[k,n,ms]of L){const b=document.querySelector(`#qk [data-k=${k}][data-n="${n}"]`);const go=()=>{b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:5,pointerType:'touch',isPrimary:true,button:0}));b.click();window.dispatchEvent(new PointerEvent('pointerup',{bubbles:true}))};ms?setTimeout(go,ms):go()}}"""
    def clean():
        if Bn('cancel').is_enabled():Bn('cancel').tap()
        g.wait_for_timeout(2600)
    B['lag']=.5;n0=N(B);g.evaluate(DN,[['buy',1,0],['buy',2,250]]);g.wait_for_timeout(3500);o=list(B['ord'].values())[n0:];OK('켬: 주문이 가는 동안 누른 2개 버튼도 이어서 나감(1개짜리, 2개짜리 차례로)',len(o)==2 and abs(float(o[1]['origQty'])/float(o[0]['origQty'])-2)<.05,[(x['side'],x['origQty']) for x in o])
    clean();n0=N(B);g.evaluate(DN,[['buy',1,0],['buy',1,60]]);g.wait_for_timeout(2500);OK('켬: 0.06초 만에 또 들어온 것은 같은 누름으로 보고 1개만',N(B)==n0+1,N(B)-n0)
    clean();n0=N(B);g.evaluate(DN,[['buy',1,0],['buy',1,200],['buy',1,330],['buy',1,460]]);g.wait_for_timeout(5000);o=list(B['ord'].values())[n0:];OK('켬: 가는 동안 세 번 더 눌러도 줄은 2개까지(모두 3번 나감)',len(o)==3,len(o))
    clean();B['lag']=0;w.b['pos'].clear();g.wait_for_timeout(2600);g.tap('#qk [data-m="1"]');g.wait_for_timeout(300)
    for n in(3,3,3):Bn('buy',n).tap();g.wait_for_timeout(1500)
    t=g.inner_text('#qk .a').replace('\n',' ');OK('시장가로 롱 9개까지 채움','롱 9개' in t,t)
    B['lag']=.5;n0=N(B);g.evaluate(DN,[['buy',1,0],['buy',1,250],['buy',1,450]]);g.wait_for_timeout(5000);o=list(B['ord'].values())[n0:];t=g.inner_text('#qk .a').replace('\n',' ')
    OK('켬: 이어 보낼 때도 10개를 넘는 것은 안 나감(9개에서 1개만 더)',len(o)==1 and '롱 10개' in t,(len(o),t,g.inner_text('#qk .t')));B['lag']=0;g.tap('#qk [data-m=""]');g.wait_for_timeout(300)
    # 앞 주문이 거절되면 줄 세운 것은 버림
    w.b['pos'].clear();g.wait_for_timeout(2600);B['lag']=.5;B['fail']=('order.place',-2019,'Margin is insufficient.','once');n0=N(B);g.evaluate(DN,[['buy',1,0],['buy',1,250]]);g.wait_for_timeout(3500);OK('켬: 앞 주문이 거절되면 뒤에 누른 것도 안 보냄',N(B)==n0,(N(B)-n0,g.inner_text('#qk .t')));B['lag']=0;B['fail']=None
    OK('켬: 오류 없음',not [e for e in E if '2019' not in e and 'Margin' not in e],E[:3]);b.close()
print('결과',OKN)
