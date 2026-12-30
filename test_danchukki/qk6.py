# 대충 잡은 손가락(빗나감, 비스듬히)으로도 줄이 끌리는지, 오른쪽 가격표로도 되는지
from qk2 import *
import sys
with sync_playwright() as pw:
    b=pw.chromium.launch();c,g,f,E=go(b,{'width':375,'height':812},'index.html',device_scale_factor=3,has_touch=True,is_mobile=True);cd=c.new_cdp_session(g);f.tap('#qb');g.wait_for_timeout(1500);f.tap('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(700);PX['ZEC'][0]-=.6;g.wait_for_timeout(2500);y0=yof(f,'new');P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q})
    def tr(x,off,ang,dist=-90,n=8):
        import math
        y=y0+off;P('touchStart',[{'x':x,'y':y}]);g.wait_for_timeout(60)
        for i in range(1,n+1):
            t=i/n;P('touchMove',[{'x':x+math.tan(math.radians(ang))*abs(dist)*t,'y':y+dist*t}]);g.wait_for_timeout(16)
        P('touchEnd',[]);g.wait_for_timeout(400);v=f.locator('#qo .c').is_visible()
        if v:f.tap('#qo [data-y="0"]');g.wait_for_timeout(200)
        f.tap('#now');g.wait_for_timeout(250);return v
    for nm,a in(('똑바로',(150,0,0)),('8px 위',(150,-8,0)),('12px 아래',(150,12,0)),('17px 위',(150,-17,0)),('비스듬히 45도',(150,0,45)),('비스듬히 55도',(120,5,55)),('왼쪽 이름표',(40,3,0)),('오른쪽 가격표',(345,-27,0)),('천천히 조금',(150,6,10,-26))):print('됨  ' if tr(*a) else '안됨',nm)
    y0=yof(f,'new');print('가격표 자리',f.evaluate("QK.grip.seat?JSON.stringify(QK.grip.seat):''"),'줄',y0-f.locator('#c').bounding_box()['y'],E);b.close()
