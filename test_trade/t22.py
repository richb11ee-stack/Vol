# 폰: 알림 배너·안내 글이 주문 버튼 위에 얹히지 않고, 배너를 눌러도 주문 버튼이 안 눌리는지(2027-01-02: 안내 글을 지우려다 시장가 정리가 눌려 주문이 나가던 것)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
PG=sys.argv[1] if len(sys.argv)>1 else 'index_e.html'
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PG=='index_e.html':  # 앱 안의 함수를 부를 수 있게 한 줄 끼운 복사본을 만들어 씀
    s_=open(R_+'/index.html',encoding='utf-8').read();j_=s_.index('// 배너: 일정과');open(R_+'/index_e.html','w',encoding='utf-8').write(s_[:j_]+'window.__e=z=>eval(z);'+s_[j_:])
sv=serve()
with sync_playwright() as pw:
    def open_(tron=True):
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w=World();w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
        g.goto(U+'manifest.json');g.evaluate("(t)=>{localStorage.btcliq='{\"tf\":\"15m\",\"sym\":\"ZEC\"}';if(t){localStorage.tron='1';localStorage.trok='1'}localStorage.theme='black'}",tron);g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+PG);g.wait_for_timeout(3000)
        g.get_by_text('차트',exact=True).last.tap(timeout=3000);g.wait_for_timeout(4500);f=[x for x in g.frames if 'btc.html' in x.url][0];return b,c,w,g,f,E
    TR=lambda g:g.evaluate("(()=>{const t=document.getElementById('toast');if(t.hidden)return null;const r=t.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    BT=lambda f:f.evaluate("[...document.querySelectorAll('#qk button')].filter(b=>b.getClientRects().length).map(b=>{const r=b.getBoundingClientRect();return [b.innerText.replace(/\\n/g,' ').slice(0,10),r.x,r.y,r.width,r.height]})")
    over=lambda t,bs:[q[0] for q in bs if q[2]<t[1]+t[3] and q[2]+q[4]>t[1] and q[1]<t[0]+t[2] and q[1]+q[3]>t[0]]
    b,c,w,g,f,E=open_()
    f.locator('#qk [data-m="1"]').tap();g.wait_for_timeout(300);f.locator('#qk [data-k=buy][data-n="2"]').tap();g.wait_for_timeout(2500)
    f.evaluate("window.__hit=[];document.getElementById('qk').addEventListener('click',e=>{const b=e.target.closest('button');if(b)__hit.push(b.innerText.replace(/\\n/g,' ').slice(0,10))},true)")
    n0=len(w.b['ord']);print('   들고 있는 것',f.inner_text('#qk .t')[:40].replace('\n',' '))
    # 1) 안내 글
    g.evaluate("__e(\"tell_('🔔 ZEC 790.00까지 내리면 알려드릴게요<br>지금 알람이 꺼져 있어요. 거래량 탭의 위쪽 알람 꺼짐을 눌러 켜야 소리가 나요')\")");g.wait_for_timeout(900)
    t=TR(g);bs=BT(f);print('   안내 글 자리',[round(x) for x in t],'겹친 주문 버튼',over(t,bs));g.screenshot(path='/tmp/ts2_note.png')
    OK('안내 글이 주문 버튼 위에 안 얹힘',not over(t,bs),over(t,bs))
    x,y=t[0]+t[2]/2,t[1]+t[3]/2
    for _ in range(2):g.touchscreen.tap(x,y);g.wait_for_timeout(350)
    g.wait_for_timeout(600);OK('안내 글을 눌러도 주문 버튼이 안 눌림',f.evaluate("__hit")==[] and len(w.b['ord'])==n0,(f.evaluate("__hit"),len(w.b['ord'])-n0))
    OK('안내 글은 누르면 사라짐',TR(g) is None,TR(g))
    # 2) 거래량 알림 배너
    f.evaluate("__hit.length=0");g.evaluate("__e(\"toast([[3,3.2,'BTC'],[5,5.1,'ETH']])\")");g.wait_for_timeout(900);t=TR(g);bs=BT(f);print('   알림 배너 자리',[round(x) for x in t]);g.screenshot(path='/tmp/ts2_pill.png')
    OK('알림 배너가 주문 버튼 위에 안 얹힘',not over(t,bs),over(t,bs))
    far=min(abs((q[2]+q[4]/2)-(t[1]+t[3]/2)) for q in bs if '정리' in q[0]);OK('알림 배너와 정리 버튼 사이가 100 넘게 떨어짐',far>100,far)
    xr=g.evaluate("(()=>{const r=document.querySelector('#toast .tx').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
    g.touchscreen.tap(xr[0],xr[1]-24);g.wait_for_timeout(400);g.touchscreen.tap(xr[0],xr[1]+24);g.wait_for_timeout(400);OK('X를 빗맞혀(위·아래 24) 눌러도 주문 버튼이 안 눌림',f.evaluate("__hit")==[] and len(w.b['ord'])==n0,(f.evaluate("__hit"),len(w.b['ord'])-n0))
    g.touchscreen.tap(xr[0],xr[1]);g.wait_for_timeout(500);OK('X를 누르면 배너가 사라짐',TR(g) is None,TR(g))
    # 3) 다른 탭으로 가면 원래 자리(아래)
    g.evaluate("__e(\"toast([[3,3.2,'BTC']])\")");g.wait_for_timeout(600);g.get_by_text('거래량',exact=True).last.tap();g.wait_for_timeout(900);t=TR(g);OK('거래량 탭에서는 배너가 원래처럼 아래에 뜸',t and t[1]>650,t)
    g.get_by_text('차트',exact=True).last.tap();g.wait_for_timeout(1200);t=TR(g);OK('차트 탭으로 돌아오면 다시 위로',t and t[1]<300,t)
    OK('오류 없음',not [e for e in E if 'toast' in e or 'tPlace' in e or 'frames' in e],E[:3]);print('   기타 오류',E[:2]);b.close()
    # 4) 주문 버튼을 안 켰으면 원래 자리 그대로
    b,c,w,g,f,E=open_(False);g.evaluate("__e(\"toast([[3,3.2,'BTC']])\")");g.wait_for_timeout(900);t=TR(g);OK('주문 버튼이 꺼져 있으면 배너는 원래처럼 아래',t and t[1]>650,t)
    g.evaluate("__e(\"tell_('안내 글 시험')\")");g.wait_for_timeout(900);t=TR(g);OK('주문 버튼이 꺼져 있으면 안내 글도 원래 자리',t and t[1]>600,t);b.close()
    # 5) 단타 탭의 주문 칸
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w=World();w.multi=True;w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U+'manifest.json');g.evaluate("()=>{localStorage.tron='1';localStorage.trok='1';localStorage.theme='black'}");g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+PG);g.wait_for_timeout(5000);g.get_by_text('단타',exact=True).last.tap();g.wait_for_timeout(2500)
    g.locator('.om[data-s=ZEC] .ob').tap();g.wait_for_timeout(3000);q=g.evaluate("(()=>{const r=document.getElementById('qd').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    g.evaluate("__e(\"toast([[3,3.2,'BTC'],[5,5.1,'ETH']])\")");g.wait_for_timeout(900);t=TR(g);print('   단타 탭: 주문 칸',[round(x) for x in q],'배너',[round(x) for x in t]);g.screenshot(path='/tmp/ts2_op.png')
    OK('단타 탭: 배너가 주문 칸에 안 가려지고 바로 위에 뜸',t and t[1]+t[3]<=q[1] and q[1]-(t[1]+t[3])<20,(t,q))
    top=g.evaluate("(()=>{const e=document.elementFromPoint(100,%f);return !!e.closest('#toast')})()"%(t[1]+t[3]/2));OK('단타 탭: 배너가 맨 위에 보임(눌림)',top,top)
    ob=g.evaluate("[document.getElementById('qd'),...[...document.querySelectorAll('#qd *')].map(e=>e.shadowRoot).filter(Boolean)].flatMap(r=>[...r.querySelectorAll('button')]).filter(b=>b.getClientRects().length&&/롱|숏|정리/.test(b.innerText)).map(b=>b.getBoundingClientRect().top)");OK('단타 탭: 배너와 주문 버튼 사이가 40 넘게 떨어짐',ob and min(ob)-(t[1]+t[3])>40,(min(ob) if ob else None,t))
    OK('단타 탭: 오류 없음',not [e for e in E if 'toast' in e or 'tPlace' in e],E[:3]);b.close()
print('결과',OKN)
