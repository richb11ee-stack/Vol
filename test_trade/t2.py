# OKX: 폰에서 주문 흐름. CORS가 되는 경우와 막힌 경우
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
def run(cors):
  w=World();O=w.o;w.CORS=cors
  with sync_playwright() as pw:
    b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));cd=c.new_cdp_session(g)
    R=lambda:g.inner_text('#qk .a').replace('\n',' ');Z=lambda:g.inner_text('#qk .z').replace('\n',' ');SAY=lambda:g.inner_text('#qk .t')
    Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    def T(k,n=None,wt=1000):Bn(k,n).tap(timeout=4000);g.wait_for_timeout(wt)
    def feed(p,wt=1300):w.feed(p);g.wait_for_timeout(wt)
    def yof(k):
        a=g.evaluate("k=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,14)===k)r.push(y);return r}",k);bb=g.locator('#c').bounding_box();return bb['y']+(a[0]+a[-1])/2 if a else None
    def drag(k,dy,x=150,n=14):
        y=yof(k);P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x,'y':y}])
        for i in range(1,n+1):P('touchMove',[{'x':x,'y':y+dy*i/n}]);g.wait_for_timeout(16)
        g.wait_for_timeout(200);return lambda:(P('touchEnd',[]),g.wait_for_timeout(400))
    last=lambda:list(O['ord'].values())[-1];tag=f'[OKX {"열림" if cors else "막힘"}] ';p=w.px;I='ZEC-USDT-SWAP'
    OK(tag+'첫 화면: OKX, 시드 2000, 1개 200',g.inner_text('#qk .ex')=='OKX' and '$2,000' in Z() and ('1개 $100' in Z() or '1개 $200' in Z()),Z())
    OK(tag+('거래소 레버리지 10배를 읽어 알림' if cors else '레버리지를 못 읽어도 화면은 정상'),('10배' in Z())==cors,Z())
    T('buy',1);o=last();OK(tag+'틱 롱 1개: post_only, 맨 앞 매수호가, 계약 수 = 200x5/가격/0.1',o['ordType']=='post_only' and float(o['px'])==p and float(o['sz'])==round(1000/p/.1) and o['reduceOnly']=='false',o)
    OK(tag+'걸어 둠 표시','주문 걸어 둠' in R() and Bn('cancel').is_enabled(),R())
    T('cancel');g.wait_for_timeout(700);OK(tag+'주문 취소',o['state']=='canceled' and '포지션 없음' in R(),(o['state'],R()))
    T('buy',1);feed(p-.5);OK(tag+'체결되면 롱 1개','롱 1개' in R() and O['pos'][I]['a']>0,R())
    g.tap('#qk [data-m="1"]');g.wait_for_timeout(200);T('buy',2,1500);o=last();OK(tag+'시장가 롱 2개 바로 체결',o['ordType']=='market' and o['state']=='filled' and '롱 3개' in R() and '체결' in SAY(),(o,R(),SAY()))
    g.tap('#qk [data-m=""]');T('sell',1);o=last();OK(tag+'틱 롱정리 1개: reduceOnly 매도',o['reduceOnly']=='true' and o['side']=='sell' and float(o['sz'])==round(O['pos'][I]['a']/3),o);feed(w.px+.6);OK(tag+'정리 체결 뒤 롱 2개','롱 2개' in R(),R())
    up=drag('new',-100);up()
    if cors:
        g.tap('#qo [data-y="1"]');g.wait_for_timeout(1500);a=list(O['alg'].values());OK(tag+'익절 걸림(조건부, 전량, 시장가)',len(a)==1 and 'tpTriggerPx' in a[0] and a[0]['tpOrdPx']=='-1' and a[0]['side']=='sell',a)
        up=drag('new',90);up();g.tap('#qo [data-y="1"]');g.wait_for_timeout(1500);OK(tag+'손절 걸림',len(O['alg'])==2,O['alg'])
        g.screenshot(path='shots/o1.png')
        # OKX 앱에서 손절을 지운 경우: 15초 안에 앱에서도 사라짐
        k=[k for k,v in O['alg'].items() if 'slTriggerPx' in v][0];del O['alg'][k];g.wait_for_timeout(17000);OK(tag+'OKX 앱에서 지운 손절은 앱 줄도 사라짐',g.evaluate("JSON.parse(localStorage['trd-o']).tps.ZEC.sl")is None,g.evaluate("localStorage['trd-o']"))
        t=float(list(O['alg'].values())[0]['tpTriggerPx']);feed(t+.5,2500);OK(tag+'익절에 닿으면 전부 정리','포지션 없음' in R() and I not in O['pos'],R())
    else:
        g.tap('#qo [data-y="1"]');g.wait_for_timeout(2500);OK(tag+'익절·손절은 OKX 앱에서 걸라고 안내하고 아무것도 안 걸림','OKX 앱에서' in SAY() and not O['alg'],SAY())
        g.wait_for_timeout(1500);g.tap('#qk [data-m="1"]');T('close',None,300);T('close',None,1800);OK(tag+'시장가 정리',I not in O['pos'] and '포지션 없음' in R(),(O['pos'],R()));g.tap('#qk [data-m=""]')
    # 레버리지
    g.wait_for_timeout(1200);g.tap('#qk .lv');g.wait_for_timeout(300);g.tap('#qkd [data-l="3"]');g.tap('#qkd [data-x=ok]');g.wait_for_timeout(2500)
    if cors:OK(tag+'레버리지 3배: OKX 설정까지 바뀜',O['lev']==3 and '3배로 바꿨어요' in SAY() and ('× 3배' in Z() or '· 3배' in Z()),(O['lev'],SAY(),Z()))
    else:OK(tag+'레버리지 3배: 앱 계산만 바뀌고 OKX 앱에서 맞추라고 안내',O['lev']==10 and 'OKX 앱에서' in SAY() and ('× 3배' in Z() or '· 3배' in Z()),(O['lev'],SAY(),Z()))
    # 양방향(헤지) 모드 계정: 처음엔 모르고 보냈다가 거절되면 모드를 바꿔 다시
    g.wait_for_timeout(1500);O['hedge']=True;n=len(O['calls']);T('buy',1,2000);k=[a for m,a in O['calls'][n:] if m=='order'];OK(tag+'포지션 모드가 다르면 거절된 주문만 모드를 바꿔 한 번 다시',len(k)==2 and 'posSide' not in k[0] and k[1].get('posSide')=='long' and len(O['ord'])>0,k);O['hedge']=False
    T('cancel');g.wait_for_timeout(500)
    O['fail']=('order','51008','Order failed. Insufficient USDT margin in account');g.evaluate("localStorage.removeItem('okhedge')");g.wait_for_timeout(1200);T('buy',1,1500);OK(tag+'증거금 부족 안내','증거금이 부족' in SAY(),SAY());O['fail']=None
    g.wait_for_timeout(1000);O['fail']=('order','50120','This API key doesn\'t have permission to use this function');T('buy',1,1500);OK(tag+'거래 권한 없음 안내','거래 권한이 없어요' in SAY(),SAY());O['fail']=None
    OK(tag+'오류 없음',not E,E[:4]);b.close()
run(True);run(False)
# 들고 있는 게 없을 때 OKX가 첫 소식을 안 보내는 경우, 그리고 끊겼다 다시 붙는 경우
w=World();w.o['quiet']=True
with sync_playwright() as pw:
    b,c,g,E=go(pw,w,who=('o',),ls=dict(trex='o'));O=w.o;g.wait_for_timeout(1500)
    OK('[OKX 조용함] 첫 소식이 없어도 5초 안에 뜸','$2,000' in g.inner_text('#qk .z') and g.locator('#qk [data-k=buy][data-n="1"]').is_enabled(),g.inner_text('#qk'))
    g.tap('#qk [data-m="1"]');t0=time.time();g.tap('#qk [data-k=buy][data-n="1"]')
    for i in range(40):
        g.wait_for_timeout(100)
        if O['ord']:break
    OK('[OKX 조용함] 눌렀을 때 주문이 0.6초 안에 나감',O['ord'] and time.time()-t0<.6,time.time()-t0);g.wait_for_timeout(1500)
    g.tap('#qk [data-m=""]');g.tap('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(1200);o=list(O['ord'].values())[-1];OK('[OKX 끊김] 틱 주문 걸어 둠',o['state']=='live')
    # 끊긴 사이에 체결
    for s in list(O['socks']):
        try:s.close()
        except Exception:pass
    O['socks'].clear();g.wait_for_timeout(300);O['socks'].clear();o['state']='filled';o['accFillSz']=o['sz'];o['avgPx']=o['px'];x=O['pos']['ZEC-USDT-SWAP'];x['a']+=float(o['sz'])
    g.wait_for_timeout(6000);OK('[OKX 끊김] 다시 붙으면 체결된 것을 알아챔(롱 약 2개, 걸어 둔 주문 없음)',('롱 2개' in g.inner_text('#qk .a') or '롱 1.9개' in g.inner_text('#qk .a')) and g.locator('#qk [data-k=cancel]').is_disabled(),g.inner_text('#qk .a'))
    OK('[OKX 끊김] 오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
