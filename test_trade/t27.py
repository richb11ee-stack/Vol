# 화면 다듬기(2027-01-02): (1) 포지션 숨기기를 켜 두면 "포지션" 글씨에 줄이 그어짐 (2) 차트 위쪽에 알림이 뜨면 다른 종목 손익 띠가 알림 아래로 비킴 (3) 양방향 계정의 주문 칸 윗줄에 평단이 항상 보임
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
exec(open(os.path.join(HERE,'t6.py'),encoding='utf-8').read().split('\nsv=serve()')[0].split('from h import *')[1])
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));s_=open(R_+'/index.html',encoding='utf-8').read();j_=s_.index('// 배너: 일정과');open(R_+'/index_e.html','w',encoding='utf-8').write(s_[:j_]+'window.__e=z=>eval(z);'+s_[j_:])
sv=serve()
with sync_playwright() as pw:
    # ---- 앱 안의 차트: 띠와 알림, 숨김 표시 ----
    w=World();B=w.b;B['pos']['BTCUSDT']=dict(a=0.01,e=w.px*60.6*1.02);B['pos']['ETHUSDT']=dict(a=-0.5,e=w.px*3.1*.97);B['pos']['ZECUSDT']=dict(a=1.2,e=w.px+3)
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U+'manifest.json');g.evaluate("()=>{localStorage.btcliq='{\"tf\":\"15m\",\"sym\":\"ZEC\"}';localStorage.tron='1';localStorage.trok='1'}");g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'index_e.html');g.wait_for_timeout(3000)
    g.get_by_text('차트',exact=True).last.tap(timeout=3000);g.wait_for_timeout(5000);f=[x for x in g.frames if 'btc.html' in x.url][0]
    PS=lambda:f.evaluate("(()=>{const e=document.getElementById('ps');if(e.hidden)return null;const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    TT=lambda:g.evaluate("(()=>{const t=document.getElementById('toast');if(t.hidden)return null;const r=t.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    p0=PS();OK('다른 종목 손익 띠가 차트 맨 위에 있음',p0 and p0[2]>40,p0)
    g.evaluate("__e(\"toast([[3,3.2,'ENA'],[5,5.1,'ETH']])\")");g.wait_for_timeout(1200);t=TT();p=PS()
    OK('알림이 차트 위쪽에 뜨면 띠가 알림 아래로 내려감(안 겹침)',t and p and p[1]>=t[1]+t[3] and p[1]-(t[1]+t[3])<30,(t,p))
    top=g.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return e&&e.tagName}",[p[0]+20,p[1]+p[3]/2]);OK('내려간 띠가 알림에 안 가려짐(그 자리 맨 위가 차트 창)',top=='IFRAME',top)
    g.evaluate("__e(\"tell_('안내 글 첫 줄<br>둘째 줄<br>셋째 줄')\")");g.wait_for_timeout(1200);t=TT();p=PS();OK('알림이 여러 줄로 길어져도 띠가 그 아래',t and p and p[1]>=t[1]+t[3],(t,p))
    g.evaluate("__e(\"shutToast()\")");g.wait_for_timeout(1200);p=PS();OK('알림이 사라지면 띠가 제자리로',p and abs(p[1]-p0[1])<1,(p0,p))
    g.evaluate("__e(\"toast([[3,3.2,'ENA']])\")");g.wait_for_timeout(900);g.get_by_text('거래량',exact=True).last.tap();g.wait_for_timeout(1000);g.evaluate("__e(\"shutToast()\")");g.get_by_text('차트',exact=True).last.tap();g.wait_for_timeout(1500);p=PS();OK('다른 탭에 다녀와도 띠가 제자리',p and abs(p[1]-p0[1])<1,(p0,p))
    po=lambda:f.evaluate("(()=>{const e=document.getElementById('po'),c=getComputedStyle(e);return [e.className,c.textDecorationLine,+c.opacity]})()")
    a=po();OK('포지션을 보이는 동안: 글씨가 보통',a[0]=='on' and a[1]=='none' and a[2]==1,a)
    f.evaluate("POSH.setLine(false)");g.wait_for_timeout(500);a=po();OK('포지션 숨기기를 켜면: 글씨에 줄이 그어지고 흐려짐',' hid' in a[0] and a[1]=='line-through' and a[2]<.7,a)
    f.evaluate("POSH.setLine(true)");g.wait_for_timeout(500);a=po();OK('다시 보이게 하면: 보통으로',a[0]=='on' and a[1]=='none',a)
    OK('오류 없음(앱)',not E,E[:3]);b.close()
    # ---- 양방향 계정: 윗줄의 평단 ----
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:LONG']=dict(a=1.2,e=p+9)
    b,c,g,E=go(pw,w);ROW="""(()=>{const a=document.querySelector('#qk .a'),s=a.querySelector('span'),m=s.querySelector('small'),sw=s.querySelector('.sw'),r=e=>{const q=e.getBoundingClientRect();return [Math.round(q.x),Math.round(q.y),Math.round(q.width),Math.round(q.height)]};return {h:a.getBoundingClientRect().height,t:s.innerText.replace(/\\n/g,' '),m:m&&r(m),mt:m&&m.innerText,sw:sw&&r(sw),s:r(s),fit:m?m.getBoundingClientRect().right<=sw.getBoundingClientRect().left+1&&m.getBoundingClientRect().bottom<=a.getBoundingClientRect().bottom+1:false}})()"""
    v=g.evaluate(ROW);OK('양방향 한쪽: 윗줄에 평단이 보임',v['mt'] and '평단' in v['mt'] and '820.19' in v['mt'] and v['fit'] and v['m'][2]>30,v);OK('양방향 한쪽: 윗줄 높이는 그대로 24, ⇄ 단추도 보임',v['h']==24 and v['sw'] and v['sw'][2]>20,v);h1=g.evaluate("[...document.querySelectorAll('#qk .g button')].map(b=>Math.round(b.getBoundingClientRect().y))")
    B['pos']['ZECUSDT:SHORT']=dict(a=-.6,e=p-6);g.wait_for_timeout(2600);v=g.evaluate(ROW);OK('양방향 롱·숏 같이: 윗줄에 평단이 보임(전에는 없었음)',v['mt'] and '820.19' in v['mt'] and v['fit'],v);OK('양방향 롱·숏 같이: ⇄ 단추가 잘리지 않음',v['sw'] and v['sw'][0]+v['sw'][2]<=v['s'][0]+v['s'][2]+1,v)
    g.tap('#qk .a>span');g.wait_for_timeout(900);v=g.evaluate(ROW);OK('숏 쪽으로 바꾸면 숏의 평단',v['mt'] and '805.19' in v['mt'] and '숏' in v['t'],v)
    h2=g.evaluate("[...document.querySelectorAll('#qk .g button')].map(b=>Math.round(b.getBoundingClientRect().y))");OK('윗줄이 바뀌어도 주문 버튼 자리는 그대로',h1==h2,(h1,h2))
    OK('오류 없음(양방향)',not E,E[:3]);b.close()
    # 한쪽(단방향) 계정은 전과 같은 한 줄
    w=World();w.b['pos']['ZECUSDT']=dict(a=1.2,e=w.px+9);b,c,g,E=go(pw,w);t=g.inner_text('#qk .a>span');OK('한쪽 계정: 전처럼 한 줄(롱 ○개 손익 · 평단)','·' in t and '820.19' in t and '평단' not in t,t);b.close()
print('결과',OKN)
