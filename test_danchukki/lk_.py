# 큰 차트에서 화면이 밀리거나 확대되지 않는지
from qk2 import *
with sync_playwright() as pw:
    OK=lambda n,v,x='':print('맞음  ' if v else '★안됨 ',n,'' if v else x);b=pw.chromium.launch()
    for w,h in((375,812),(320,568)):
        c,g,f,E=go(b,{'width':w,'height':h},'index.html',device_scale_factor=2,has_touch=True,is_mobile=True);cd=c.new_cdp_session(g);P=lambda t,q:(cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q}),g.wait_for_timeout(16));f.tap('#qb');g.wait_for_timeout(1200)
        m=lambda:g.evaluate("[scrollY,visualViewport.scale,document.scrollingElement.scrollHeight-innerHeight]");wm=lambda:(m(),f.evaluate("[scrollY,document.scrollingElement.scrollHeight-innerHeight]"));OK(f'{w}x{h} 뒤 목록이 안 밀리게 잠김',m()[2]<=0,m())
        def sw(y0,y1,x=w//2):
            P('touchStart',[{'x':x,'y':y0}])
            for i in range(1,11):P('touchMove',[{'x':x,'y':y0+(y1-y0)*i/10}])
            P('touchEnd',[]);g.wait_for_timeout(250)
        for y0 in(130,h-150,h-85,h-30):sw(y0,y0-90);sw(y0,min(h-5,y0+90))
        OK('어디를 밀어도 안 밀림',wm()[0][0]==0 and wm()[1][0]==0,wm())
        for ya,yb in((200,h-150),(h-170,h-120),(h-90,h-30)):
            P('touchStart',[{'x':60,'y':ya,'id':0},{'x':w-60,'y':yb,'id':1}])
            for i in range(1,11):P('touchMove',[{'x':60+9*i,'y':ya,'id':0},{'x':w-60-9*i,'y':yb,'id':1}])
            P('touchEnd',[]);g.wait_for_timeout(200)
        OK('두 손가락으로도 화면 크기 그대로',abs(m()[1]-1)<.001,m())
        s0=f.evaluate("document.querySelector('#syms').scrollLeft");P('touchStart',[{'x':250,'y':20}]);[P('touchMove',[{'x':250-15*i,'y':20}]) for i in range(1,12)];P('touchEnd',[]);g.wait_for_timeout(400);OK('종목 줄은 옆으로 밀림',f.evaluate("document.querySelector('#syms').scrollLeft")>s0)
        g.get_by_text('거래량',exact=True).last.click();g.wait_for_timeout(700);sw(h-200,h-420);g.wait_for_timeout(500);OK('목록 화면은 그대로 스크롤됨',g.evaluate("scrollY")>50,m());OK('오류 없음',not E,E);c.close()
    b.close()
