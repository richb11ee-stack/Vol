# 체결·정리 뒤 차트의 평단 줄이 바로 바뀌는지(2027-01-02). 전에는 포지션을 3초에 한 번만 읽어서 줄이 최대 3초 늦게 떴음.
# 주문 칸이 체결을 알아채면 포지션 읽기(pos.js)에 바로 다시 물어보게 함(kick). 읽기만 하고 주문은 안 나가는지, 너무 자주 묻지 않는지도 봄.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
exec(open(os.path.join(HERE,'t6.py'),encoding='utf-8').read().split('\nsv=serve()')[0].split('from h import *')[1])
OLD=len(sys.argv)>1 and sys.argv[1]=='old'   # 고치기 전 판으로 재 볼 때(얼마나 늦었는지 숫자만)
sv=serve()
HOOK="()=>{const o=POSH.set;POSH.set=(...a)=>{window.__pn=(window.__pn||0)+1;return o(...a)};window.__amt=()=>(window.posAmt?window.posAmt('b','ZEC'):(JSON.parse(localStorage.pos||'{}').l||[]).filter(p=>p.s==='ZEC').map(p=>p.a))}"
# 포지션을 막 읽은 직후(다음 읽기까지 가장 오래 남은 때)를 기다림: 고치기 전이라면 여기서부터 거의 3초를 기다려야 줄이 바뀜
def after_poll(g):
    n=g.evaluate("window.__pn||0");g.wait_for_function("n=>(window.__pn||0)>n",arg=n,timeout=9000);g.wait_for_timeout(250)
WAIT="""async want=>{const t0=performance.now();for(;;){const a=window.__amt();if(want(a))return Math.round(performance.now()-t0);if(performance.now()-t0>6000)return -1;await new Promise(r=>setTimeout(r,8))}}"""
def until(g,cond):return g.evaluate("async()=>{const want="+cond+";const t0=performance.now();for(;;){const a=window.__amt();if(want(a))return Math.round(performance.now()-t0);if(performance.now()-t0>6000)return -1;await new Promise(r=>setTimeout(r,8))}}")
npos=lambda w:sum(1 for c in w.b['calls'] if c[0]=='v2/account.position')
nord=lambda w:sum(1 for c in w.b['calls'] if c[0] in('order.place','order.cancel','algoOrder.place','algoOrder.cancel'))
with sync_playwright() as pw:
    w=World();b,c,g,E=go(pw,w);g.wait_for_timeout(1500);g.evaluate(HOOK)
    # 1) 시장가로 들어감 → 줄이 바로
    g.evaluate("document.querySelector('#qk .k [data-m=\"1\"]').click()");g.wait_for_timeout(300);after_poll(g)
    g.evaluate("document.querySelector('#qk [data-k=buy][data-n=\"1\"]').click()");ms=until(g,"a=>a.length>0");print('   시장가 진입 → 차트가 포지션을 앎:',ms,'ms')
    if not OLD:OK('시장가로 들어가면 차트의 평단 줄이 0.6초 안에 생김(전에는 최대 3초)',0<=ms<600,ms)
    # 2) 틱 주문이 나중에 체결됨 → 줄이 바로
    g.evaluate("document.querySelector('#qk .k [data-m=\"\"]').click()");g.wait_for_timeout(1300);a0=g.evaluate("window.__amt()")[0]
    g.evaluate("document.querySelector('#qk [data-k=buy][data-n=\"2\"]').click()");g.wait_for_timeout(1200);live=[o for o in w.b['ord'].values() if o['status']=='NEW'];assert live,w.b['ord']
    after_poll(g);w.feed(w.px-w.tick*2);ms=until(g,"a=>a.length>0&&Math.abs(a[0]-%r)>1e-9"%a0);print('   틱 주문 체결 → 차트가 바뀐 수량을 앎:',ms,'ms')
    if not OLD:OK('걸어 둔 틱 주문이 체결되면 줄의 수량이 1.2초 안에 바뀜(전에는 최대 3초 넘게)',0<=ms<1200,ms)
    # 3) 시장가 정리 → 줄이 바로 사라짐
    g.wait_for_timeout(1200);after_poll(g);o0=nord(w)
    g.evaluate("document.querySelector('#qk [data-k=close]').click()");g.wait_for_timeout(250);g.evaluate("document.querySelector('#qk [data-k=close]').click()");ms=until(g,"a=>a.length===0");print('   시장가 정리 → 차트에서 줄이 사라짐:',ms,'ms')
    if not OLD:OK('시장가 정리를 하면 줄이 0.6초 안에 사라짐',0<=ms<600,ms)
    if OLD:b.close();sys.exit()
    # 4) 가만히 있을 때는 전처럼 3초에 한 번만 물어봄
    g.evaluate("document.querySelector('#qk .k [data-m=\"1\"]').click()");g.wait_for_timeout(200);g.evaluate("document.querySelector('#qk [data-k=buy][data-n=\"1\"]').click()");g.wait_for_timeout(2500)
    n0=npos(w);g.wait_for_timeout(6600);n=npos(w)-n0;OK('포지션을 들고 가만히 있으면 전처럼 3초에 한 번만 물어봄(6.6초에 2~3번)',2<=n<=3,n)
    # 5) 주문 칸과 차트가 계속 다르게 나와도(다른 계정 키 등) 같은 상태에서는 세 번까지만 더 물어봄
    o1=nord(w);real=g.evaluate("()=>{window.__real=window.posAmt;window.posAmt=()=>[999];return 1}");n0=npos(w);g.wait_for_timeout(9200);n=npos(w)-n0;OK('주문 칸과 차트가 계속 달라도 더 물어보는 것은 세 번까지만(9.2초에 평소 3~4번 + 3번)',3<=n<=7,n)
    g.evaluate("window.posAmt=window.__real");g.wait_for_timeout(1500)
    # 6) 아무리 많이 불러도 10초에 8번까지만
    g.wait_for_timeout(9000);n0=npos(w);g.evaluate("async()=>{for(let i=0;i<80;i++){POS.kick('b');await new Promise(r=>setTimeout(r,40))}}");g.wait_for_timeout(300);n=npos(w)-n0;OK('바로 읽기를 80번 불러도 10초에 12번까지만 더 물어봄(3.5초에 12~13번)',12<=n<=13,n)
    OK('바로 읽기 때문에 나간 주문은 하나도 없음',nord(w)==o1,(o1,nord(w)))
    # 7) 화면을 안 볼 때와 요청이 실패하고 있을 때는 안 물어봄
    g.wait_for_timeout(10500);g.evaluate("()=>{window.__aw=POSH.awake;POSH.awake=()=>false}");g.wait_for_timeout(1300);n0=npos(w);g.evaluate("for(let i=0;i<5;i++)POS.kick('b')");g.wait_for_timeout(900);OK('화면을 안 보는 동안에는 바로 읽기를 불러도 안 물어봄',npos(w)==n0,npos(w)-n0)
    g.evaluate("POSH.awake=window.__aw");g.wait_for_timeout(2500);w.b['fail']=('v2/account.position',-1003,'Too many requests');n0=npos(w);g.wait_for_function("1",timeout=100);g.wait_for_timeout(3400);n1=npos(w);g.evaluate("for(let i=0;i<5;i++)POS.kick('b')");g.wait_for_timeout(1500);OK('바이낸스가 요청을 거절하고 있을 때는 바로 읽기를 불러도 더 안 물어봄',n1>n0 and npos(w)==n1,(n0,n1,npos(w)));w.b['fail']=None;g.wait_for_timeout(7000)
    # 8) 다른 칸(컴퓨터에서 차트를 나눠 볼 때)의 주문 쪽이 알리면 포지션을 읽는 칸이 바로 읽음
    after_poll(g);g.wait_for_timeout(11000);after_poll(g);n0=npos(w);g.evaluate("dispatchEvent(new StorageEvent('storage',{key:'poskick',newValue:String(Date.now())}))");g.wait_for_timeout(500);OK('다른 칸이 알리면(저장소 신호) 0.5초 안에 다시 읽음',npos(w)==n0+1,npos(w)-n0)
    OK('오류 없음',not E,E[:3]);b.close()
    # 8-1) 인터넷이 느려서 포지션 답이 0.6초 뒤에 올 때: 평소 차례로 묻던 중(답이 오기 전)에 체결되면, 그 낡은 답은 버리고 새로 물은 답으로 그림
    w=World();w.b['plag']=.6;b,c,g,E=go(pw,w);g.wait_for_timeout(2000);g.evaluate(HOOK);g.evaluate("document.querySelector('#qk .k [data-m=\"1\"]').click()");g.wait_for_timeout(300)
    SAMP="async n=>{const o=[],t0=performance.now();while(performance.now()-t0<n){o.push([Math.round(performance.now()-t0),window.__amt().length]);await new Promise(r=>setTimeout(r,15))}return o}"
    n=g.evaluate("window.__pn||0");g.wait_for_function("n=>(window.__pn||0)>n",arg=n,timeout=9000);g.wait_for_timeout(3150)   # 다음 차례 질문이 막 나간 때(답은 0.6초 뒤)
    g.evaluate("document.querySelector('#qk [data-k=buy][data-n=\"1\"]').click()");r=g.evaluate(SAMP,2600);first=next((t for t,k in r if k),-1);print('   답이 0.6초 늦을 때, 묻던 중에 시장가 진입 → 줄:',first,'ms')
    OK('포지션 답이 0.6초 늦게 와도, 묻던 중에 체결되면 1초 안에 줄이 생김(왕복 한 번 0.6초 + 여유)',0<=first<1300,first)
    OK('한번 생긴 줄이 낡은 답 때문에 다시 사라졌다 나타나지 않음',all(k for t,k in r if t>first),[x for x in r if x[0]>first and not x[1]][:3])
    n=g.evaluate("window.__pn||0");g.wait_for_function("n=>(window.__pn||0)>n",arg=n,timeout=9000);g.wait_for_timeout(3150)
    g.evaluate("document.querySelector('#qk [data-k=close]').click()");g.wait_for_timeout(200);g.evaluate("document.querySelector('#qk [data-k=close]').click()");r=g.evaluate(SAMP,2600);first=next((t for t,k in r if not k),-1);print('   답이 0.6초 늦을 때, 묻던 중에 시장가 정리 → 줄 사라짐:',first,'ms')
    OK('답이 늦어도 정리하면 1초 안에 줄이 사라지고, 낡은 답 때문에 다시 나타나지 않음',0<=first<1300 and all(not k for t,k in r if t>first),(first,[x for x in r if x[0]>first and x[1]][:3]))
    OK('오류 없음(답이 늦을 때)',not E,E[:3]);b.close()
    # 9) 양방향 계정: 롱을 든 채 숏을 시장가로 → 숏 줄도 바로
    w=HW();B=w.b;B['hedge']=True;B['pos']['ZECUSDT:LONG']=dict(a=1.2,e=w.px+9);b,c,g,E=go(pw,w);g.wait_for_timeout(1500);g.evaluate(HOOK)
    g.evaluate("document.querySelector('#qk .k [data-m=\"1\"]').click()");g.wait_for_timeout(300);g.tap('#qk .a>span');g.wait_for_timeout(700);after_poll(g)
    g.evaluate("document.querySelector('#qk [data-k=sell][data-n=\"1\"]').click()");ms=until(g,"a=>a.length>1");print('   양방향: 숏 추가 → 차트가 숏도 앎:',ms,'ms');OK('양방향 계정: 롱을 든 채 숏을 넣으면 숏 줄이 0.6초 안에 생김',0<=ms<600,(ms,g.evaluate("window.__amt()")));OK('오류 없음(양방향)',not E,E[:3]);b.close()
print('결과',OKN)
