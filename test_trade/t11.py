# 체결 소리와 말풍선: 앱(index.html) 안의 큰 차트에서. 틱 주문이 체결되면 "체결되었습니다"가 한 번 나고, 시장가와 취소는 소리 없음
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
HOOK="""()=>{window.__say=0;window.__arm=0;window.__play=[];const s=window.fillSay,a=window.fillArm;window.fillSay=b=>{__say++;return s(b)};window.fillArm=b=>{__arm++;return a(b)};const P=AudioBufferSourceNode.prototype,o=P.start;P.start=function(){__play.push(+(this.buffer?.duration||0).toFixed(2));return o.apply(this,arguments)}}"""
def app(pw,w,ls):
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    L=dict(btcliq='{"tf":"15m","sym":"ZEC"}',bigbb='0',tron='1',trok='1',bell='0');L.update(ls)
    g.goto(U+'manifest.json');g.evaluate("([L])=>{for(const k in L)localStorage[k]=L[k]}",[L]);g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'index.html');g.wait_for_timeout(3000);g.evaluate(HOOK);g.get_by_text('차트',exact=True).last.tap(timeout=3000);g.wait_for_timeout(4500)
    f=[x for x in g.frames if 'btc.html' in x.url][0];return b,c,g,f,E
with sync_playwright() as pw:
    w=World();B=w.b;b,c,g,f,E=app(pw,w,{});cd=c.new_cdp_session(g);p=w.px
    Bn=lambda k,n=None:f.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    def T(k,n=None,wt=900):Bn(k,n).tap(timeout=4000);g.wait_for_timeout(wt)
    S=lambda:g.evaluate("[__say,__play.length,__play.slice(-1)[0]||0,__arm]")
    OK('알람은 꺼 둔 상태로 시작',g.evaluate("localStorage.bell")!='1' and S()[:2]==[0,0],S())
    T('buy',1);o=list(B['ord'].values())[-1];OK('틱 롱 1개를 걸어 둠: 아직 소리 없음, 버튼을 누를 때 소리를 깨워 둠',o['status']=='NEW' and S()[:2]==[0,0] and S()[3]>=1,S())
    w.feed(p-.02);g.wait_for_timeout(2600);s=S();OK('체결되면 "체결되었습니다" 한 번(약 1초짜리 소리)',B['pos'] and s[0]==1 and s[1]==1 and .7<s[2]<1.6,(s,B['pos']))
    OK('소리 장치가 켜져 있음(알람 단추는 꺼짐 그대로)',g.evaluate("[ac.state,document.getElementById('bell').textContent]")[0]=='running' and '꺼짐' in g.evaluate("document.getElementById('bell').textContent"),g.evaluate("[ac.state,document.getElementById('bell').textContent]"))
    g.wait_for_timeout(2500);OK('기다려도 다시 안 남',S()[:2]==[1,1],S())
    f.locator('#qk [data-m="1"]').tap();g.wait_for_timeout(300);T('buy',1,1500);OK('시장가 주문은 소리 없음',len(B['ord'])==2 and S()[:2]==[1,1],S())
    f.locator('#qk [data-m=""]').tap();g.wait_for_timeout(300);w.feed(p+.5);g.wait_for_timeout(1300);T('buy',1);n=len(B['ord']);T('cancel',None,1800);OK('걸었다가 취소하면 소리 없음',n==3 and S()[:2]==[1,1],(n,S()))
    # 반 정리(틱)도 체결되면 소리
    g.wait_for_timeout(1300);T('half',None,300);T('half',None,1200);o=list(B['ord'].values())[-1];w.feed(float(o['price'])+.02);g.wait_for_timeout(2800);s=S();OK('틱 정리 주문이 체결돼도 소리',s[0]==2 and s[1]==2,(s,o['status'],o['side']))
    # 말풍선
    txt=f.evaluate("""()=>{const P=CanvasRenderingContext2D.prototype,o=P.fillText;window.__tx=[];P.fillText=function(t){__tx.push(String(t));return o.apply(this,arguments)};return 1}""")
    a=f.evaluate("(()=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,14)==='new')r.push(y);return r})()");bb=f.locator('#c').bounding_box();fe=g.evaluate("(()=>{const r=document.querySelector('#liq iframe').getBoundingClientRect();return[r.left,r.top]})()");y=fe[1]+bb['y']+(a[0]+a[-1])/2;x=fe[0]+150
    P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x,'y':y}]);g.wait_for_timeout(500);t1=f.evaluate("__tx.filter(t=>t.includes('끌어서')).length")
    for i in range(1,15):P('touchMove',[{'x':x,'y':y-110*i/14}]);g.wait_for_timeout(16)
    g.wait_for_timeout(250);P('touchEnd',[]);g.wait_for_timeout(500);OK('평단 줄을 눌러도 "끌어서 익절·손절" 말풍선이 안 뜸',t1==0 and f.evaluate("__tx.filter(t=>t.includes('끌어서')).length")==0,t1)
    OK('줄은 그대로 끌려서 익절 확인 창이 뜸',f.locator('#qo .c').is_visible() and '익절' in f.inner_text('#qo .c p'),f.inner_text('#qo') if f.locator('#qo').count() else '')
    g.screenshot(path='shots/fill.png');OK('오류 없음',not E,E[:3]);b.close()
    # 같은 종목을 단타 탭 주문 칸에서도 보고 있어도 소리는 한 번
    w=World();w.multi=True;B=w.b;b,c,g,f,E=app(pw,w,{});p=w.px;S=lambda:g.evaluate("[__say,__play.length]")
    f.locator('#qk [data-k=buy][data-n="1"]').tap();g.wait_for_timeout(1000);g.get_by_text('단타',exact=True).last.tap();g.wait_for_timeout(2500)
    ob=g.locator('.om .ob');n=ob.count()
    if n:ob.first.tap();g.wait_for_timeout(2500)
    g.get_by_text('차트',exact=True).last.tap();g.wait_for_timeout(1500);o=[x for x in B['ord'].values() if x['status']=='NEW'][-1];w.feed(float(o['price'])-.02);g.wait_for_timeout(3500);s=S();OK('주문 화면이 둘이어도 체결 소리는 한 번',s==[1,1] and n>0,(s,n));OK('오류 없음(둘)',not E,E[:3]);b.close()
print('결과',OKN)
