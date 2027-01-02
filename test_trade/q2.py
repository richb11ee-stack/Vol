# 빠른 주문: 단타 탭 주문 칸(앱 화면 안), PC 마우스에서도 한 번만 나가는지
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve()
with sync_playwright() as pw:
    # 단타 탭
    w=World();w.multi=True;B=w.b
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U+'manifest.json');g.evaluate("()=>{localStorage.tron='1';localStorage.trok='1';localStorage.trquick='1'}");g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'index.html');g.wait_for_timeout(5000);g.get_by_text('단타',exact=True).last.tap();g.wait_for_timeout(2500)
    g.locator('.om[data-s=ZEC] .ob').tap();g.wait_for_timeout(3500);cd=c.new_cdp_session(g)
    r=g.evaluate("(()=>{const h=[...document.querySelectorAll('#qd *')].map(e=>e.shadowRoot).filter(Boolean)[0]||document.getElementById('qd');const b=h.querySelector('[data-k=buy][data-n=\"1\"]').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2,!!h.querySelector('.qz')]})()")
    NP=lambda:len([1 for m,p in B['calls'] if m=='order.place'])
    OK('단타 탭: ⚡ 표시가 있음',r[2]);n0=NP()
    P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':r[0],'y':r[1]}]);g.wait_for_timeout(500);a=NP()-n0;P('touchEnd',[]);g.wait_for_timeout(1200)
    OK('단타 탭: 닿는 순간 1개, 떼도 더 안 나감',a==1 and NP()-n0==1,(a,NP()-n0));OK('단타 탭: 오류 없음',not [e for e in E if 'trade' in e or 'TR' in e],E[:3]);b.close()
    # PC 마우스
    w=World();b,c,g,E=go(pw,w,vp=(1500,900),pc=True,ls=dict(trquick='1'));B=w.b;N=lambda:len(B['ord']);bb=g.locator('#qk [data-k=buy][data-n="1"]').bounding_box();x,y=bb['x']+bb['width']/2,bb['y']+bb['height']/2
    g.mouse.move(x,y);g.mouse.down();g.wait_for_timeout(500);a=N();g.mouse.up();g.wait_for_timeout(1200);OK('PC 마우스: 누르는 순간 1개, 떼도 더 안 나감',a==1 and N()==1,(a,N()))
    g.locator('#qk [data-k=cancel]').click();g.wait_for_timeout(1800);n0=N();g.mouse.move(x,y);g.mouse.down();g.mouse.move(x+300,y-200,steps=4);g.mouse.up();g.wait_for_timeout(1200);OK('PC 마우스: 누른 채 밖으로 끌고 나가 떼도 1개',N()==n0+1,N()-n0)
    g.locator('#qk [data-k=cancel]').click();g.wait_for_timeout(1800);g.wait_for_timeout(900);g.evaluate("localStorage.trkey='1'");g.reload();g.wait_for_timeout(4000);n0=N();g.keyboard.press('1');g.wait_for_timeout(1300);OK('PC 숫자키: 빠른 주문을 켜도 1개',N()==n0+1,N()-n0)
    OK('PC: 오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
