# 폰: 위쪽 띠(다른 종목 손익)가 익절 줄 위에 얹히지 않음. 평단이 맨 위에 있고 익절을 바로 아래(띠가 내려가 있던 자리)에 걸었을 때
import sys,os,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
exec([l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'t15.py'),encoding='utf-8').read().split('\n') if l.startswith('REC=')][0])
sv=serve();SHOT=sys.argv[1] if len(sys.argv)>1 else ''
def run(pw_,tag,far):
    w=World();B=w.b
    B['pos']['BTCUSDT']=dict(a=0.01,e=w.px*60.6*1.02);B['pos']['ETHUSDT']=dict(a=-0.5,e=w.px*3.1*.97);B['pos']['HYPEUSDT']=dict(a=-30,e=w.px*.031*.99)
    b=pw_.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':375,'height':812},service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul',device_scale_factor=3,has_touch=True,is_mobile=True)
    c.add_init_script(REC);w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append('PAGEERR '+str(e)))
    g.goto(U+'manifest.json');g.evaluate("([L])=>{for(const k in L)localStorage[k]=L[k]}",[dict(btcliq='{"tf":"15m","sym":"ZEC"}',bigbb='0',tron='1',trok='1')]);g.evaluate(KEYS.replace('WHO',json.dumps(['b'])))
    g.goto(U+'btc.html');g.wait_for_timeout(3500);cd=c.new_cdp_session(g)
    w.feed(w.px*1.035);g.wait_for_timeout(1500)
    g.locator('#qk [data-m="1"]').click();g.wait_for_timeout(200);g.locator('#qk [data-k=sell][data-n="1"]').click();g.wait_for_timeout(1900);g.locator('#qk [data-m=""]').click();g.wait_for_timeout(300)
    cb=g.locator('#c').bounding_box()
    def yof(k):
        a=g.evaluate("k=>{const r=[];for(let y=0;y<900;y+=.25)if(TR.grip.hit(y,1.01)===k)r.push(y);return r}",k);return (a[0]+a[-1])/2 if a else None
    PS="(()=>{const e=document.getElementById('ps');if(!e||e.hidden)return null;const r=e.getBoundingClientRect(),c=document.getElementById('c').getBoundingClientRect();return [r.top-c.top,r.bottom-c.top,r.width]})()"
    ps=lambda:(g.evaluate("()=>TR.paint()"),g.wait_for_timeout(250),g.evaluate(PS))[2]
    # 띠의 손 닿는 자리는 위로 4, 아래로 1 더 넓음(단추의 ::after). 줄을 잡는 자리는 줄에서 위아래 14
    clear=lambda p,y:p is not None and (p[0]-4>=y+14-.6 or p[1]+1<=y-14+.6)
    P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q})
    def pull(y,d,hold=None):
        x0=150;Y=cb['y']+y;P('touchStart',[{'x':x0,'y':Y}])
        for i in range(1,15):P('touchMove',[{'x':x0,'y':Y+d*i/14}]);g.wait_for_timeout(16)
        g.wait_for_timeout(250);r=hold() if hold else None;P('touchEnd',[]);g.wait_for_timeout(500);return r
    ye=yof('new');p0=ps();print('   ',tag,'평단 줄',round(ye,1),'띠',p0)
    OK(tag+' 평단이 맨 위: 띠가 손익 칸 아래에 있음',p0 is not None and p0[0]>=ye+9-.6,(p0,ye))
    # 평단 줄을 잡아 띠가 있던 자리(또는 그 아래)까지 끌기
    mid=pull(ye,far,lambda:g.evaluate(PS))
    OK(tag+' 끄는 동안 띠가 끄는 줄을 안 덮음',clear(mid,ye+far),(mid,ye+far))
    ok=g.locator('#qo [data-y="1"]').is_visible();OK(tag+' 끌어서 익절 확인 칸이 뜸',ok)
    if ok:g.locator('#qo [data-y="1"]').click();g.wait_for_timeout(1800)
    a=list(B['alg'].values());OK(tag+' 익절이 걸림',len(a)==1 and a[0]['type']=='TAKE_PROFIT_MARKET',a)
    g.wait_for_timeout(3600);yt=yof('tp');ye=yof('new');p=ps();print('   ',tag,'평단',round(ye,1),'익절',yt and round(yt,1),'띠',p)
    OK(tag+' 띠가 보임(없애지 않음)',p is not None and p[2]>60,p)
    OK(tag+' 띠가 익절 줄 위에 안 얹힘(줄 잡는 자리 14 비움)',yt is not None and clear(p,yt),(p,yt))
    OK(tag+' 띠가 평단 줄(손익 칸)도 안 덮음',clear(p,ye),(p,ye))
    OK(tag+' 띠가 차트 안에 있음',p is not None and p[0]>=-.6 and p[1]<=cb['height']-60,(p,cb['height']))
    if SHOT:g.screenshot(path=f'{SHOT}_{tag}.png')
    # 띠가 있던 왼쪽에서 익절 줄을 잡아 더 아래로 끌 수 있어야 함(전에는 띠가 눌려 다른 종목으로 넘어감)
    if yt is not None:
        pull(yt,36);sym=g.evaluate("JSON.parse(localStorage.btcliq||'{}').sym");card=g.locator('#qo [data-y="0"]').is_visible()
        OK(tag+' 익절 줄을 왼쪽에서 잡아 끌 수 있음(띠에 안 막힘, 종목 그대로)',card and sym=='ZEC',(card,sym))
        if card:g.locator('#qo [data-y="0"]').click();g.wait_for_timeout(600)
        p2=ps();y2=yof('tp');print('    취소 직후 익절',y2 and round(y2,1),'평단',round(yof('new'),1),'띠',p2,'차트 높이',g.locator('#c').bounding_box()['height'],cb['height']);g.wait_for_timeout(3300);p3=ps();y3=yof('tp');print('    3초 뒤 익절',y3 and round(y3,1),'띠',p3)
        OK(tag+' 취소한 뒤에도 띠가 익절 줄을 안 덮음',clear(p2,y2) and clear(p3,y3),(p2,y2,p3,y3))
    OK(tag+' 익절은 하나 그대로(끌다 취소해도 주문 안 나감)',len(B['alg'])==1,list(B['alg'].values()))
    # 띠를 누르면 그 종목으로 넘어가는 것은 그대로
    g.locator('#ps button').first.click();g.wait_for_timeout(900);s2=g.evaluate("JSON.parse(localStorage.btcliq||'{}').sym");OK(tag+' 띠를 누르면 그 종목으로 넘어감(그대로)',s2 in('BTC','ETH','HYPE'),s2)
    OK(tag+' 오류 없음',not E,E[:3]);b.close()
with sync_playwright() as pw_:
    run(pw_,'익절이 띠 자리',38);run(pw_,'익절이 띠 바로 아래',62);run(pw_,'익절이 멀리',120)
print('결과',OKN)
