# 폰: 차트 맨 위에서 포지션을 잡았을 때. 손익 칸은 자기 줄 위에, 위쪽 띠(다른 종목 손익)는 그 아래로, 오른쪽 가격 이름표는 자기 줄 옆에만
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve();SHOT=sys.argv[1] if len(sys.argv)>1 else ''
REC="""window.__d=[];window.__rec=0;(()=>{const P=CanvasRenderingContext2D.prototype;for(const n of['fillRect','roundRect']){const f=P[n];P[n]=function(...a){if(window.__rec&&this.canvas.id==='c')__d.push([n,+a[0],+a[1],+a[2],+a[3],String(this.fillStyle),String(this.strokeStyle)]);return f.apply(this,a)}}})()"""
GR,RD=('#0ecb81','#f6465d')
def run(pw_,tag,pc=False,top=True,others=True):
    w=World();B=w.b
    if others:B['pos']['BTCUSDT']=dict(a=0.01,e=w.px*60.6*1.02);B['pos']['ETHUSDT']=dict(a=-0.5,e=w.px*3.1*.97);B['pos']['HYPEUSDT']=dict(a=-30,e=w.px*.031*.99)
    b=pw_.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    k=dict(viewport={'width':1500 if pc else 375,'height':900 if pc else 812},service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul')
    if not pc:k.update(device_scale_factor=3,has_touch=True,is_mobile=True)
    c=b.new_context(**k);c.add_init_script(REC);w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append('PAGEERR '+str(e)))
    g.goto(U+'manifest.json');g.evaluate("([L])=>{for(const k in L)localStorage[k]=L[k]}",[dict(btcliq='{"tf":"15m","sym":"ZEC"}',bigbb='0',tron='1',trok='1')]);g.evaluate(KEYS.replace('WHO',json.dumps(['b'])))
    g.goto(U+'btc.html'+('?pc' if pc else ''));g.wait_for_timeout(3500);cd=c.new_cdp_session(g)
    Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    if top:w.feed(w.px*1.035);g.wait_for_timeout(1500)
    else:w.feed(w.px*.992);g.wait_for_timeout(1200)
    g.locator('#qk [data-m="1"]').click();g.wait_for_timeout(200);Bn('sell',1).click();g.wait_for_timeout(1900);g.locator('#qk [data-m=""]').click();g.wait_for_timeout(300)
    cb=g.locator('#c').bounding_box();pwid=cb['width']-62
    def yof(k):
        a=g.evaluate("k=>{const r=[];for(let y=0;y<900;y+=.25)if(TR.grip.hit(y,1.01)===k)r.push(y);return r}",k);return (a[0]+a[-1])/2 if a else None
    def snap():
        g.evaluate("()=>{__d=[];__rec=1;TR.paint()}");g.wait_for_timeout(250);d=g.evaluate("()=>{__rec=0;return __d}")
        pill=[x for x in d if x[0]=='fillRect' and abs(x[1])<.01 and abs(x[4]-18)<.01 and x[5] in(GR,RD)];etag=[x for x in d if x[0]=='roundRect' and abs(x[1]-pwid-.6)<.6 and abs(x[4]-18.8)<.1 and x[6] in(GR,RD)]
        ttag=[x for x in d if x[0]=='fillRect' and abs(x[1]-pwid)<.6 and abs(x[3]-62)<.6 and abs(x[4]-18)<.01 and any(x[5].replace(' ','').startswith(c) for c in('#0b9e66','#d83c54','rgba(11,158,102','rgba(216,60,84'))]
        ps=g.evaluate("(()=>{const e=document.getElementById('ps');if(!e||e.hidden)return null;const r=e.getBoundingClientRect(),c=document.getElementById('c').getBoundingClientRect();return [r.top-c.top,r.bottom-c.top,r.width]})()")
        return dict(pill=pill[-1][2]+9 if pill else None,etag=etag[-1][2]+9.4 if etag else None,ttag=[x[2]+9 for x in ttag[-1:]],ps=ps)
    ye=yof('new');s=snap();print('   ',tag,'평단 줄',round(ye,1),s)
    OK(tag+' 손익 칸이 평단 줄 바로 위에 있음(떨어지지 않음)',s['pill'] is not None and abs(s['pill']-ye)<1.6,(s['pill'],ye))
    if not pc and others:
        OK(tag+' 위쪽 띠가 보임',s['ps'] is not None and s['ps'][2]>60,s['ps'])
        if top:OK(tag+' 띠가 손익 칸을 안 가리고 바로 아래로 내려감',s['ps'][0]>=s['pill']+9-.6 and s['ps'][0]<s['pill']+26,(s['ps'],s['pill']))
        else:OK(tag+' 평단이 위쪽이 아니면 띠는 제자리(맨 위)',abs(s['ps'][0])<.6,s['ps'])
    if SHOT:g.screenshot(path=f'{SHOT}_{tag}_a.png')
    # 평단 줄을 잡아(띠가 있던 왼쪽에서) 아래로 끌어 익절 걸기
    x0=150;Y=cb['y']+ye
    if pc:g.mouse.move(x0,Y);g.mouse.down();[(g.mouse.move(x0,Y+90*i/14),g.wait_for_timeout(16)) for i in range(1,15)];g.wait_for_timeout(200);g.mouse.up()
    else:
        P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x0,'y':Y}])
        for i in range(1,15):P('touchMove',[{'x':x0,'y':Y+90*i/14}]);g.wait_for_timeout(16)
        g.wait_for_timeout(200);P('touchEnd',[])
    g.wait_for_timeout(500);ok=g.locator('#qo [data-y="1"]').is_visible();OK(tag+' 평단 줄을 왼쪽에서 잡아 끌 수 있음(띠에 안 막힘)',ok,g.evaluate("document.getElementById('btcliq')?1:JSON.parse(localStorage.btcliq||'{}').sym"))
    if ok:g.locator('#qo [data-y="1"]').click();g.wait_for_timeout(1800)
    a=list(B['alg'].values());OK(tag+' 익절이 걸림',len(a)==1 and a[0]['type']=='TAKE_PROFIT_MARKET',a)
    g.wait_for_timeout(3600);yt=yof('tp');ye=yof('new');s=snap();print('   ',tag,'평단',round(ye,1),'익절',yt and round(yt,1),s)
    OK(tag+' 익절 가격 이름표가 익절 줄 바로 옆에 있음',yt is not None and len(s['ttag'])==1 and abs(s['ttag'][0]-yt)<1.6,(s['ttag'],yt))
    # 현재가 자리는 두 줄(평단, 익절)의 가격과 자리로 계산
    if yt is not None and a:
        pe=B['pos']['ZECUSDT']['e'];pt=float(a[0]['triggerPrice']);yp=ye+(w.px-pe)*(yt-ye)/(pt-pe) if pt!=pe else ye
        if s['etag'] is None:OK(tag+' 평단 가격 이름표: 자리가 없으면 안 그림(다른 줄 옆에 붙지 않음)',True)
        else:OK(tag+' 평단 가격 이름표: 현재가 칸을 건너가지 않고 자기 줄 가까이(40 안)',abs(s['etag']-ye)<=40.5 and ((s['etag']<=yp+1)==(ye<=yp+.01) or abs(s['etag']-ye)<11),(s['etag'],ye,yp))
        OK(tag+' 평단 가격 이름표가 익절 줄 옆에 가 있지 않음',s['etag'] is None or abs(s['etag']-yt)>abs(s['etag']-ye),(s['etag'],ye,yt))
    if SHOT:g.screenshot(path=f'{SHOT}_{tag}_b.png')
    OK(tag+' 오류 없음',not E,E[:3]);b.close()
with sync_playwright() as pw_:
    run(pw_,'폰 맨 위');run(pw_,'폰 가운데',top=False);run(pw_,'폰 띠 없음',others=False);run(pw_,'PC',pc=True)
print('결과',OKN)
