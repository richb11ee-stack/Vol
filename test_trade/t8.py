# PC 앱(index.html?pc) 안에서: 주문 칸이 뜨고, 차트 밖을 누른 뒤에도 숫자키가 먹는지
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve();w=World();B=w.b
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':1500,'height':900},service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U+'manifest.json');g.evaluate("()=>{localStorage.btcliq='{\"tf\":\"15m\",\"sym\":\"ZEC\"}';localStorage.tron='1';localStorage.trok='1';localStorage.trkey='1'}");g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'pc.html');g.wait_for_timeout(6000)
    fr=[f for f in g.frames if 'btc.html' in f.url];print('   틀',[f.url[-40:] for f in g.frames])
    if not fr:
        for t in('차트','큰 차트'):
            try:g.get_by_text(t,exact=True).last.click(timeout=1500);g.wait_for_timeout(4000);break
            except Exception:pass
        fr=[f for f in g.frames if 'btc.html' in f.url]
    fr=[f for f in fr if 'slot' not in f.url] or fr
    OK('PC 앱 안에 큰 차트가 뜸',len(fr)>=1,[f.url for f in g.frames])
    if fr:
        f=fr[0];g.wait_for_timeout(1500);vis=f.locator('#qk').is_visible();OK('PC 앱 안에서 주문 칸이 뜸',vis,f.url)
        if vis:
            bb=f.locator('#qk').bounding_box();OK('주문 칸이 화면 안에 다 들어옴',bb['x']+bb['width']<=1501 and bb['y']+bb['height']<=901,bb);g.screenshot(path='shots/q6.png')
            n=len(B['ord']);f.locator('#c').click(position={'x':200,'y':150});g.keyboard.press('1');g.wait_for_timeout(1300);OK('차트를 누른 뒤 1 = 주문',len(B['ord'])==n+1,len(B['ord'])-n)
            g.mouse.click(5,5);g.evaluate("document.activeElement&&document.activeElement.blur&&document.activeElement.blur();window.focus()");g.keyboard.press('c');g.wait_for_timeout(1300);OK('차트 밖(앱 화면)을 누른 뒤에도 C = 모두 취소',not [o for o in B['ord'].values() if o['status']=='NEW'],[o['status'] for o in B['ord'].values()])
    OK('PC 앱 오류 없음',not [e for e in E if 'TR' in e or 'qk' in e or 'trade' in e],E[:4]);print('   기타',E[:3]);b.close()
print('결과',OKN)
