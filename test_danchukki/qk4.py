# 컴퓨터: 마우스가 줄에 닿으면 또렷해지고, 끌면 걸림
from qk2 import *
with sync_playwright() as pw:
    b=pw.chromium.launch();c,g,f,E=go(b,{'width':1500,'height':860},'index.html?pc');OK=lambda n,v,x='':print('맞음  ' if v else '★안됨 ',n,'' if v else x)
    f.click('#qb');g.wait_for_timeout(1500);f.click('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(600)
    def feed(p,w_=1500):
        PX['ZEC'][0]=round(p,2)
        for w in WS:
            try:w.send(json.dumps({'data':{'e':'aggTrade','E':1,'s':'ZECUSDT','p':f'{p:.2f}','T':f.evaluate('Date.now()')}}))
            except Exception:pass
        g.wait_for_timeout(w_)
    feed(PX['ZEC'][0]-.6);x=f.locator('#c').bounding_box()['x']+420;y=yof(f,'new');g.mouse.move(x,y-60);g.wait_for_timeout(300);cur=lambda:f.evaluate("getComputedStyle(document.querySelector('#c')).cursor");OK('줄 밖은 십자 모양',cur()=='crosshair',cur());g.mouse.move(x,y);g.wait_for_timeout(300);OK('줄 위는 위아래 모양',cur()=='ns-resize',cur());g.screenshot(path='pc_1.png')
    g.mouse.down();g.mouse.move(x,y-70,steps=12);g.wait_for_timeout(200);g.screenshot(path='pc_2.png');g.mouse.up();g.wait_for_timeout(300);OK('확인 창',f.locator('#qo .c').is_visible());f.click('#qo [data-y="1"]');g.wait_for_timeout(900);A=f.evaluate("JSON.parse(localStorage.qkpaper).alg");OK('익절 걸림',len(A)==1 and A[0]['type']=='TAKE_PROFIT_MARKET',A)
    y=yof(f,'tp');g.mouse.move(x+50,y);g.wait_for_timeout(300);OK('마우스 대면 ✕ 나옴',f.locator('#qo .p[data-d=tp]').is_visible());g.mouse.move(x+50,y+90);g.wait_for_timeout(300);OK('떼면 숨음',not f.locator('#qo .p[data-d=tp]').is_visible())
    g.mouse.move(x+50,y);g.wait_for_timeout(200);q=f.locator('#qo [data-c=tp]').bounding_box();g.mouse.move(q['x']+8,q['y']+8,steps=20);g.wait_for_timeout(200);ok=f.locator('#qo .p[data-d=tp]').is_visible();OK('✕까지 가는 동안 안 사라짐',ok)
    if ok:g.mouse.click(q['x']+8,q['y']+8);g.wait_for_timeout(200);q=f.locator('#qo [data-c=tp]').bounding_box();g.mouse.click(q['x']+8,q['y']+8);g.wait_for_timeout(900);OK('지워짐',not f.evaluate("JSON.parse(localStorage.qkpaper).alg"))
    OK('오류 없음',not E,E);b.close()
