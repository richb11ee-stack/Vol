# 틱 주문을 더 빨리(2027-01-03): (1) 바이낸스 실시간 알림이 오면 바로 다시 읽음(체결을 0.5~1초 기다리지 않고 알아챔) (2) 방금 건 틱 주문은 다시 읽지 않고도 알아서, 연달아 누른 주문이 왕복 한 번을 더 기다리지 않음
# (3) 알림이 안 되거나 끊겨도 전처럼 돌아감 (4) 10개 한도와 주문 내용은 천천히 누를 때와 똑같음
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
B_="(k,n)=>document.querySelector('#qk [data-k='+k+'][data-n=\"'+n+'\"]')"
PRESS="async([seq,gap])=>{const B="+B_+";for(const[k,n]of seq){B(k,n).dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));await new Promise(r=>setTimeout(r,gap))}}"
top=lambda g:g.evaluate("document.querySelector('#qk .a>span').innerText.replace(/\\n/g,' ')")
npos=lambda w:sum(1 for c in w.b['calls'] if c[0]=='account.position')
orders=lambda w:[(c[1]['side'],c[1]['quantity'],c[1].get('reduceOnly','')) for c in w.b['calls'] if c[0]=='order.place']
def until(g,js,ms=4000):return g.evaluate("async ms=>{const f=()=>("+js+");const t0=performance.now();while(!f()){if(performance.now()-t0>ms)return -1;await new Promise(r=>setTimeout(r,5))}return Math.round(performance.now()-t0)}",ms)
def watch(g,js):g.evaluate("void(window.__w=(async()=>{const f=()=>("+js+");while(!f())await new Promise(r=>setTimeout(r,4));return performance.now()})())")
def since(g,t0):return round(g.evaluate("window.__w")-t0)
ON=os.environ.get('UDS','1')!='0'
with sync_playwright() as pw:
    if not ON:print('이 시험은 실시간 알림이 되는 가짜 거래소로 돌립니다(UDS=0이면 건너뜀)');print('결과',OKN);sys.exit()
    # ---------- 1) 연결, 체결을 바로 알아챔 ----------
    w=World();b,c,g,E=go(pw,w);g.wait_for_timeout(1500)
    OK('실시간 알림이 붙음(열쇠를 한 번 받고 연결 하나)',w.udslog==[('path',True)] and len(w.uds)==1 and sum(1 for x in w.b['calls'] if x[0]=='userDataStream.start')==1,(w.udslog,len(w.uds)))
    OK('열쇠 요청에는 키만 보냄(서명 없음)',all(set(x[1])=={'apiKey'} for x in w.b['calls'] if x[0].startswith('userDataStream.')))
    g.tap('#qk .a button');g.wait_for_timeout(500);t=g.evaluate("document.querySelector('#qkd')?.innerText||''");OK('주문 설정 창에 "실시간 체결 알림: 연결됨"','실시간 체결 알림: 연결됨' in t.replace('\n',' '),t[-200:]);g.evaluate("document.querySelector('#qkd [data-x=no]').click()");g.wait_for_timeout(300)
    g.evaluate(PRESS,[[['buy',1]],0]);g.wait_for_timeout(1300);OK('틱 롱 1개가 걸림',[o['status'] for o in w.b['ord'].values()]==['NEW'] and '걸어' in top(g),top(g))
    ts=[]
    for i in range(3):   # 체결 → 윗줄이 바뀔 때까지(세 번: 걸고 체결시키기를 되풀이)
        if i:g.evaluate(PRESS,[[['buy',1]],0]);g.wait_for_timeout(1300)
        v=top(g);watch(g,"document.querySelector('#qk .a>span').innerText.replace(/\\n/g,' ')!=="+json.dumps(v));t0=g.evaluate("performance.now()");w.feed(w.px-w.tick*2);ts.append(since(g,t0));g.wait_for_timeout(900)
    print('   체결 → 주문 칸이 알아챔:',ts,'ms');OK('걸어 둔 주문이 체결되면 0.2초 안에 알아챔(전에는 0.5초마다 확인)',max(ts)<200,ts)
    ms=until(g,"(window.posAmt('b','ZEC')||[]).length>0",1500);OK('차트의 평단 줄도 바로(이미 바뀌어 있음)',0<=ms<300,ms)
    # 체결 직후 정리 버튼이 바로 살아남
    g.wait_for_timeout(800);n0=len(orders(w));g.evaluate(PRESS,[[['buy',1]],0]);g.wait_for_timeout(1300);watch(g,"(()=>{const b=("+B_+")('sell',1);return !b.disabled&&/정리/.test(b.textContent)})()");t0=g.evaluate("performance.now()")
    OK('롱을 들고 있으면 숏 쪽 버튼은 롱정리',g.evaluate("("+B_+")('sell',1).textContent").find('롱정리')>=0)
    g.evaluate(PRESS,[[['sell',1]],0]);g.wait_for_timeout(900);o=orders(w);OK('정리 버튼을 누르면 줄이는 주문(reduceOnly)이 나감',o[-1][0]=='SELL' and o[-1][2]=='true',o[-3:])
    # ---------- 2) 알림이 쏟아져도 요청이 늘지 않음, 주문은 안 나감 ----------
    g.wait_for_timeout(11000);n0=npos(w);o0=len(orders(w));t0=time.time()
    for i in range(120):w.upush(dict(e='ACCOUNT_UPDATE',a=dict(m='ORDER',P=[])));g.wait_for_timeout(25)   # (time.sleep으로 쉬면 그동안 가짜 거래소가 화면의 요청에 답을 못 함)
    dt=time.time()-t0;n=npos(w)-n0;print(f'   알림 120개({dt:.1f}초) 동안 포지션 읽기 {n}번');OK('알림이 120개 쏟아져도 그 때문에 읽는 것은 10초에 15번까지(평소 확인 포함 8~26번)',8<=n<=26,n)
    OK('알림 때문에 나간 주문은 하나도 없음',len(orders(w))==o0,(o0,len(orders(w))))
    v=top(g);w.b['pos']['ZECUSDT']=dict(a=3.0,e=w.px-1);
    for i in range(40):w.upush(dict(e='ACCOUNT_UPDATE',a=dict(m='ORDER',P=[])));g.wait_for_timeout(25)
    ms=until(g,"document.querySelector('#qk .a>span').innerText.replace(/\\n/g,' ')!=="+json.dumps(v),2500);OK('알림이 쏟아지는 중에도 바뀐 포지션은 화면에 들어옴(읽기가 끊기지 않음)',0<=ms<2000,ms)
    # ---------- 3) 끊김, 열쇠 만료 ----------
    n=len(w.udslog)
    for s,f in list(w.uds):
        try:s.close()
        except Exception:pass
    w.uds.clear();g.wait_for_timeout(600);w.b['pos'].pop('ZECUSDT',None);v=top(g);ms=until(g,"document.querySelector('#qk .a>span').innerText.replace(/\\n/g,' ')!=="+json.dumps(v),2500);OK('알림 연결이 끊긴 동안에도 전처럼 주기적으로 확인해서 알아챔(1.3초 안)',0<=ms<1300,ms)
    g.wait_for_timeout(3200);OK('끊기면 몇 초 안에 다시 붙음',len(w.udslog)==n+1 and w.udslog[-1][1] and len(w.uds)==1,(w.udslog,len(w.uds)))
    n=len(w.udslog);w.upush(dict(e='listenKeyExpired'));g.wait_for_timeout(5500);OK('열쇠가 만료됐다는 알림이 오면 새로 받아 다시 붙음',len(w.udslog)==n+1 and w.udslog[-1][1],w.udslog)
    # 화면을 안 볼 때는 끊고, 다시 보면 붙음
    n=len(w.udslog);g.evaluate("postMessage({show:false},location.origin)");g.wait_for_timeout(700);w.upush(dict(e='ACCOUNT_UPDATE',a={}));c0=npos(w);g.wait_for_timeout(1500)
    OK('차트를 안 볼 때는 알림 연결을 끊고 읽지도 않음',npos(w)==c0,npos(w)-c0)
    g.evaluate("postMessage({show:true},location.origin)");g.wait_for_timeout(2500);OK('다시 보면 새로 붙음',len(w.udslog)==n+1 and w.udslog[-1][1],w.udslog)
    OK('오류 없음(1~3)',not E,E[:3]);b.close()
    # ---------- 4) 주소 모양: 첫 모양이 안 되면 다른 모양으로 ----------
    w=World();w.b['udsform']='query';b,c,g,E=go(pw,w);g.wait_for_timeout(4500)
    OK('첫 주소 모양이 거절되면 다른 모양으로 바꿔 붙음',w.udslog[:2]==[('path',False),('query',True)] and len(w.uds)==1,w.udslog)
    g.evaluate(PRESS,[[['buy',1]],0]);g.wait_for_timeout(1300);v=top(g);watch(g,"document.querySelector('#qk .a>span').innerText.replace(/\\n/g,' ')!=="+json.dumps(v));t0=g.evaluate("performance.now()");w.feed(w.px-w.tick*2);ms=since(g,t0)
    OK('그 모양(봉투에 싸여 오는 알림)으로도 체결을 바로 알아챔',ms<200,ms);OK('오류 없음(4)',not E,E[:3]);b.close()
    # ---------- 5) 알림이 아예 안 되는 경우: 전과 똑같이 돌아감 ----------
    w=World();w.b['uds']=False;b,c,g,E=go(pw,w);g.wait_for_timeout(9000)
    k=sum(1 for x in w.b['calls'] if x[0]=='userDataStream.start');OK('열쇠를 못 받으면 연결을 안 하고, 다시 해 보는 것도 드물게(12초에 4번 이하)',not w.udslog and 1<=k<=4,(w.udslog,k))
    g.tap('#qk .a button');g.wait_for_timeout(500);t=g.evaluate("document.querySelector('#qkd')?.innerText||''");OK('주문 설정 창에 "연결 안 됨"','실시간 체결 알림: 연결 안 됨' in t.replace('\n',' '),t[-200:]);g.evaluate("document.querySelector('#qkd [data-x=no]').click()");g.wait_for_timeout(300)
    g.evaluate(PRESS,[[['buy',1]],0]);g.wait_for_timeout(1300);v=top(g);watch(g,"document.querySelector('#qk .a>span').innerText.replace(/\\n/g,' ')!=="+json.dumps(v));t0=g.evaluate("performance.now()");w.feed(w.px-w.tick*2);ms=since(g,t0)
    OK('알림 없이도 체결을 전처럼 알아챔(0.8초 안)',ms<800,ms);OK('오류 없음(5)',not E,E[:3]);b.close()
    # ---------- 6) 연달아 누르기: 왕복 0.08초 ----------
    for gap,lim in((30,45),(120,25),(250,25)):
        w=World();b,c,g,E=go(pw,w,net=.08);g.wait_for_timeout(1800);w.b['at']=[]
        g.evaluate(PRESS,[[['buy',1],['buy',2]],gap]);g.wait_for_timeout(1300);at=w.b['at'];o=[t for t,m in at if m=='order.place']
        if len(o)!=2:OK(f'간격 {gap}ms: 주문 둘',False,[m for t,m in at]);b.close();continue
        d=round((o[1]-o[0])*1000);rd=[m for t,m in at if o[0]<t<o[1] and m!='order.place'];want=max(gap,80)
        print(f'   간격 {gap}ms: 둘째 주문이 {d}ms 뒤에 닿음, 그 사이 읽기 {len(rd)}개')
        OK(f'간격 {gap}ms로 두 버튼을 누르면 둘째가 기다리지 않고 나감(첫 주문 답을 기다리는 것 말고는 {lim}ms 안)',d-want<=lim,(d,want))
        if gap<80:OK('첫 주문의 답을 기다린 뒤 다시 읽지 않고 바로 보냄(그 사이 읽기 0개)',not rd,rd)
        OK(f'물량은 1개, 2개 그대로(간격 {gap}ms)',[x[1] for x in orders(w)]==['0.616','1.233'],orders(w));OK('오류 없음',not E,E[:3]);b.close()
    # ---------- 7) 빨리 눌러도 천천히 누를 때와 같은 주문, 10개 한도 ----------
    SEQ=[['buy',1],['buy',2],['buy',3],['buy',3],['buy',3],['buy',1],['buy',2],['buy',1]]   # 1+2+3+3=9, 3은 넘어서 안 나감, 1 → 10, 그 뒤는 안 나감
    res={}
    for name,gap,net in(('천천히',1700,0),('빨리',170,.08),('아주 빨리',60,.08),('빨리(왕복 0)',170,0)):
        w=World();b,c,g,E=go(pw,w,net=net);g.wait_for_timeout(1800);g.evaluate(PRESS,[SEQ,gap]);g.wait_for_timeout(2500);res[name]=orders(w)
        u=sum(float(x[1]) for x in orders(w))/0.6165;print(f'   {name}: 주문 {len(orders(w))}건, 합 {u:.2f}개');OK(f'{name}: 10개를 넘지 않음',u<=10.05,u)
        if name=='천천히':OK('천천히 누르면 1,2,3,3,1 = 10개에서 멈춤',[x[1] for x in orders(w)]==['0.616','1.233','1.849','1.849','0.616'],orders(w))
        # 다 체결시키고 정리도 같은 순서로
        w.feed(w.px-w.tick*3);g.wait_for_timeout(1500);n0=len(orders(w));g.evaluate(PRESS,[[['sell',1],['sell',2],['sell',3],['sell',3],['sell',3]],gap]);g.wait_for_timeout(2500);res[name+' 정리']=orders(w)[n0:]
        q=sum(float(x[1]) for x in orders(w)[n0:]);OK(f'{name}: 정리 주문은 모두 줄이는 주문이고 합이 들고 있는 물량 이하',all(x[0]=='SELL' and x[2]=='true' for x in orders(w)[n0:]) and q<=6.17,(q,orders(w)[n0:]));b.close()
    OK('빨리 눌러도(0.17초 간격) 천천히 누를 때와 똑같은 주문이 나감',res['빨리']==res['천천히'] and res['빨리(왕복 0)']==res['천천히'],(res['빨리'],res['천천히']))
    OK('정리도 빨리 누를 때와 천천히 누를 때가 같음',res['빨리 정리']==res['천천히 정리'] and res['빨리(왕복 0) 정리']==res['천천히 정리'],(res['빨리 정리'],res['천천히 정리']))
    OK('아주 빨리(0.06초 간격) 눌러도 나간 주문은 모두 버튼에 적힌 물량(1·2·3개)의 사는 주문이고, 누른 횟수보다 많지 않음(같은 버튼을 0.15초 안에 또 누른 것 등은 빠짐)',all(x[0]=='BUY' and x[1] in('0.616','1.233','1.849') and x[2]=='' for x in res['아주 빨리']) and len(res['아주 빨리'])<=len(SEQ),res['아주 빨리'])
    # ---------- 8) 거래소 조회가 방금 건 주문을 아직 모를 때(주문 직후 0.6초 동안 "그런 주문 없음")도 10개 한도가 지켜짐 ----------
    for net in(0,.08):
        w=World();w.b['late']=.6;b,c,g,E=go(pw,w,net=net);g.wait_for_timeout(1800);g.evaluate(PRESS,[[['buy',3],['buy',2],['buy',3],['buy',2],['buy',3],['buy',2]],170]);g.wait_for_timeout(2500)
        u=sum(float(x[1]) for x in orders(w))/0.6165;print(f'   조회가 0.6초 늦을 때(왕복 {net}초): 주문 {[x[1] for x in orders(w)]}, 합 {u:.2f}개');OK(f'조회가 주문을 0.6초 늦게 알아도 10개를 넘지 않음(왕복 {net}초)',u<=10.05 and len(orders(w))>=3,(u,orders(w)));OK('오류 없음(8)',not E,E[:3]);b.close()
print('결과',OKN)
