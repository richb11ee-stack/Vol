# 소리 다섯 가지: 전부 정리, 시장가 정리, 익절, 손절. 앱(index.html) 안에서, 폰과 PC
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
HOOK="""()=>{window.__k=[];window.__play=[];const s=window.fillSay;window.fillSay=(b,k)=>{__k.push(k||'FILL');return s(b,k)};const P=AudioBufferSourceNode.prototype,o=P.start;P.start=function(){__play.push(+(this.buffer?.duration||0).toFixed(2));return o.apply(this,arguments)}}"""
def app(pw,w,pc=False):
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);k=dict(viewport={'width':1500,'height':900} if pc else {'width':375,'height':812},service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul')
    if not pc:k.update(device_scale_factor=2,has_touch=True,is_mobile=True)
    c=b.new_context(**k);w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    L=dict(btcliq='{"tf":"15m","sym":"ZEC"}',bigbb='0',tron='1',trok='1',bell='0',qktip2='1')
    g.goto(U+'manifest.json');g.evaluate("([L])=>{for(const k in L)localStorage[k]=L[k]}",[L]);g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'index.html'+('?pc' if pc else ''));g.wait_for_timeout(3000);g.evaluate(HOOK)
    if not pc:g.get_by_text('차트',exact=True).last.tap(timeout=3000)
    g.wait_for_timeout(4500);f=[x for x in g.frames if 'btc.html' in x.url][0];cd=c.new_cdp_session(g)
    Bn=lambda k,n=None:f.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    def T(k,n=None,wt=900):(Bn(k,n).click if pc else Bn(k,n).tap)(timeout=4000);g.wait_for_timeout(wt)
    def mode(m):(f.locator(f'#qk [data-m="{m}"]').click if pc else f.locator(f'#qk [data-m="{m}"]').tap)();g.wait_for_timeout(300)
    def drag(k,dy):
        a=f.evaluate("k=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,14)===k)r.push(y);return r}",k);bb=f.locator('#c').bounding_box();fe=g.evaluate("(()=>{const r=document.querySelector('#liq iframe').getBoundingClientRect();return[r.left,r.top]})()");y=fe[1]+bb['y']+(a[0]+a[-1])/2;x=fe[0]+150
        P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x,'y':y}])
        for i in range(1,15):P('touchMove',[{'x':x,'y':y+dy*i/14}]);g.wait_for_timeout(16)
        g.wait_for_timeout(250);P('touchEnd',[]);g.wait_for_timeout(450);f.tap('#qo [data-y="1"]');g.wait_for_timeout(1400)
    return b,c,g,f,E,T,mode,drag
K=lambda g:g.evaluate("[__k,__play.length]")
with sync_playwright() as pw:
    # 1 전부 정리(틱): 익절이 걸려 있어도 "전부 정리되었습니다"만
    w=World();B=w.b;b,c,g,f,E,T,mode,drag=app(pw,w);p=w.px;mode(1);T('buy',1,1500);mode('');drag('new',-110);OK('준비: 롱을 들고 익절을 걸어 둠',B['pos'] and len(B['alg'])==1 and K(g)==[[],0],(B['pos'],len(B['alg']),K(g)))
    T('all',None,300);T('all',None,1200);o=[x for x in B['ord'].values() if x['status']=='NEW'][-1];OK('전부 정리를 걸어 둔 동안은 소리 없음',K(g)==[[],0],K(g));w.feed(float(o['price'])+.02);g.wait_for_timeout(4500)
    OK('전부 정리가 체결되면 "전부 정리되었습니다" 한 번, 익절 소리는 안 남',not B['pos'] and K(g)==[['ALL'],1],(K(g),B['pos']));OK('남은 익절은 지워짐',len(B['alg'])==0,B['alg']);OK('오류 없음 1',not E,E[:3]);b.close()
    # 2 시장가 정리
    w=World();B=w.b;b,c,g,f,E,T,mode,drag=app(pw,w);mode(1);T('buy',1,1500);mode('');drag('new',90);n=len(B['alg']);T('close',None,300);T('close',None,3500)
    OK('시장가 정리가 끝나면 "정리되었습니다" 한 번, 손절 소리는 안 남',n==1 and not B['pos'] and K(g)==[['OUT'],1],(n,K(g),B['pos']));g.wait_for_timeout(2500);OK('기다려도 그대로',K(g)==[['OUT'],1],K(g));OK('오류 없음 2',not E,E[:3]);b.close()
    # 3 익절이 닿음
    w=World();B=w.b;b,c,g,f,E,T,mode,drag=app(pw,w);p=w.px;mode(1);T('buy',1,1500);mode('');drag('new',-110);drag('new',90);a=list(B['alg'].values());tp=max(float(x['triggerPrice']) for x in a);sl=min(float(x['triggerPrice']) for x in a)
    OK('준비: 익절과 손절을 둘 다 걸어 둠',len(a)==2 and tp>p>sl,(tp,p,sl));w.feed(tp-.3);g.wait_for_timeout(1500);OK('익절 바로 아래까지 와도 아직 소리 없음',B['pos'] and K(g)==[[],0],K(g));w.feed(tp+.05);g.wait_for_timeout(4500);OK('익절이 닿으면 "익절되었습니다" 한 번',not B['pos'] and K(g)==[['TP'],1],(K(g),B['pos']));g.wait_for_timeout(3000);OK('남은 손절은 지워지고 소리는 다시 안 남',len(B['alg'])==0 and K(g)==[['TP'],1],(len(B['alg']),K(g)));OK('오류 없음 3',not E,E[:3]);b.close()
    # 4 손절이 닿음
    w=World();B=w.b;b,c,g,f,E,T,mode,drag=app(pw,w);p=w.px;mode(1);T('buy',1,1500);mode('');drag('new',-110);drag('new',90);a=list(B['alg'].values());sl=min(float(x['triggerPrice']) for x in a);w.feed(sl+.3);g.wait_for_timeout(1500);w.feed(sl-.05);g.wait_for_timeout(4500)
    OK('손절이 닿으면 "손절되었습니다" 한 번',not B['pos'] and K(g)==[['SL'],1],(K(g),B['pos']));OK('오류 없음 4',not E,E[:3]);b.close()
    # 5 거래소 앱에서 직접 정리(가격이 익절·손절과 멀 때): 소리 없음
    w=World();B=w.b;b,c,g,f,E,T,mode,drag=app(pw,w);mode(1);T('buy',1,1500);mode('');drag('new',-110);drag('new',90);B['pos'].clear();g.wait_for_timeout(4500)
    OK('다른 데서 정리해 포지션이 사라지면(가격은 그대로) 소리 없음, 익절·손절은 지워짐',K(g)==[[],0] and len(B['alg'])==0,(K(g),len(B['alg'])));OK('오류 없음 5',not E,E[:3]);b.close()
    # 6 숏: 익절은 아래
    w=World();B=w.b;b,c,g,f,E,T,mode,drag=app(pw,w);p=w.px;mode(1);T('sell',1,1500);mode('');drag('new',110);a=list(B['alg'].values());tp=float(a[0]['triggerPrice']);w.feed(tp+.3);g.wait_for_timeout(1500);w.feed(tp-.05);g.wait_for_timeout(4500)
    OK('숏의 익절(아래쪽)이 닿아도 "익절되었습니다"',tp<p and not B['pos'] and K(g)==[['TP'],1],(tp,p,K(g)));OK('오류 없음 6',not E,E[:3]);b.close()
    # 7 PC
    w=World();B=w.b;b,c,g,f,E,T,mode,drag=app(pw,w,pc=True);p=w.px;T('buy',1);o=list(B['ord'].values())[-1];w.feed(p-.02);g.wait_for_timeout(3000);OK('PC: 틱 주문이 체결되면 "체결되었습니다"',o['type']=='LIMIT' and B['pos'] and K(g)==[['FILL'],1] and g.evaluate("ac.state")=='running',(K(g),g.evaluate("ac?.state")))
    T('close',None,300);T('close',None,3500);OK('PC: 시장가 정리 "정리되었습니다"',not B['pos'] and K(g)[0]==['FILL','OUT'] and K(g)[1]==2,K(g));OK('오류 없음 7',not E,E[:3]);b.close()
print('결과',OKN)
