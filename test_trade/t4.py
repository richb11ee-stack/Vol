# 앱(index.html) 안에서 뜨는지, 차트를 밀 때 느려지지 않는지
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
with sync_playwright() as pw:
    w=World();b,c,g,E=go(pw,w);cd=c.new_cdp_session(g)
    def fps(tag):
        g.evaluate("()=>{window.__f=[];let t=performance.now();const f=n=>{__f.push(n-t);t=n;if(__f.length<400)requestAnimationFrame(f)};requestAnimationFrame(f)}")
        P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':200,'y':300}])
        for i in range(1,90):P('touchMove',[{'x':200+(i%45)*3*(1 if i<45 else -1)+(0 if i<45 else 135),'y':300}]);g.wait_for_timeout(12)
        P('touchEnd',[]);g.wait_for_timeout(300);f=sorted(g.evaluate("__f"));return round(sum(f)/len(f),1),round(f[int(len(f)*.95)],1),len(f)
    g.locator('#qk [data-m="1"]').tap();g.locator('#qk [data-k=buy][data-n="2"]').tap();g.wait_for_timeout(1500)
    a=fps('on');g.tap('#qk .ex');g.wait_for_timeout(300);g.tap('#qkd [data-x=off]');g.wait_for_timeout(800);o=fps('off');print('   켰을 때 한 장 평균/느린 5%',a,' 껐을 때',o)
    OK('주문 버튼을 켜도 차트 미는 속도가 그대로',a[0]<=o[0]*1.25+1.5,(a,o));OK('오류 없음',not E,E[:3]);b.close()
    # 앱 안에서
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w=World();w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U+'manifest.json');g.evaluate("()=>{localStorage.btcliq='{\"tf\":\"15m\",\"sym\":\"ZEC\"}';localStorage.tron='1';localStorage.trok='1'}");g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'index.html');g.wait_for_timeout(3000)
    try:g.get_by_text('차트',exact=True).last.tap(timeout=3000)
    except Exception as e:print('   차트 탭 못 찾음',str(e)[:80])
    g.wait_for_timeout(4500);fr=[f for f in g.frames if 'btc.html' in f.url];OK('앱 안에 큰 차트가 뜸',len(fr)==1,[f.url for f in g.frames])
    if fr:
        f=fr[0];OK('앱 안에서 주문 버튼이 뜨고 잔고를 읽음',f.locator('#qk').is_visible() and '$1,000' in f.inner_text('#qk .z'),f.inner_text('#qk'));bb=f.locator('#qk').bounding_box();OK('버튼이 화면 안에 다 들어옴',bb and bb['y']+bb['height']<=812 and bb['x']>=0,bb);g.screenshot(path='shots/app.png')
        f.locator('#qk [data-k=buy][data-n="1"]').tap();g.wait_for_timeout(1200);OK('앱 안에서 주문이 나감',len(w.b['ord'])==1,w.b['ord'])
    OK('앱 안 오류 없음',not [e for e in E if 'trade' in e or 'TR' in e or 'qk' in e],E[:5]);print('   기타 오류',E[:3]);b.close()
print('결과',OKN)
