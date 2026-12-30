from qk1 import *
def yof(f,k):
    a=f.evaluate("k=>{const r=[];for(let y=0;y<900;y+=1)if(QK.grip.hit(y,14)===k)r.push(y);return r}",k);b=f.locator('#c').bounding_box();return b['y']+(a[0]+a[-1])/2 if a else None
def drag(f,cd,k,dy,hold=False,n=14,x=150,dx=0):
    k={'#qo .h':'new','#qo .p[data-d=sl]':'sl','#qo .p[data-d=tp]':'tp'}.get(k,k);y=yof(f,k);P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x,'y':y}])
    if hold:f.page.wait_for_timeout(500)
    for i in range(1,n+1):P('touchMove',[{'x':x+dx*i/n,'y':y+dy*i/n}]);f.page.wait_for_timeout(16)
    f.page.wait_for_timeout(200)
    return lambda:(P('touchEnd',[]),f.page.wait_for_timeout(400))
if __name__=='__main__':
  with sync_playwright() as pw:
    b=pw.chromium.launch();c,g,f,E=go(b,{'width':375,'height':812},'index.html',device_scale_factor=3,has_touch=True,is_mobile=True);cd=c.new_cdp_session(g)
    f.tap('#qb');g.wait_for_timeout(1500);T=lambda k,n:(f.tap(f'#qk [data-k={k}][data-n="{n}"]'),g.wait_for_timeout(1300))
    def feed(p):
        PX['ZEC'][0]=p
        for w in WS[-1:]:w.send(json.dumps({'data':{'e':'aggTrade','E':1,'s':'ZECUSDT','p':f'{p:.2f}','T':f.evaluate('Date.now()')}}))
    p0=PX['ZEC'][0];T('buy',1);feed(p0-.6);g.wait_for_timeout(1400);T('buy',1);feed(p0-3);g.wait_for_timeout(1400);feed(p0-1);g.wait_for_timeout(1400);g.screenshot(path='tp_0.png');up=drag(f,cd,'#qo .h',-105);g.screenshot(path='tp_1.png');up();g.screenshot(path='tp_2.png');f.tap('#qo [data-y="1"]');g.wait_for_timeout(1500)
    up=drag(f,cd,'#qo .h',75);g.screenshot(path='tp_3.png');up();f.tap('#qo [data-y="1"]');g.wait_for_timeout(1500);g.wait_for_timeout(3200);g.screenshot(path='tp_4.png');y=yof(f,'tp');g.touchscreen.tap(200,y);g.wait_for_timeout(300);g.screenshot(path='tp_8.png');g.wait_for_timeout(3200);print(E);f.tap('#qb');g.wait_for_timeout(700);g.screenshot(path='tp_5.png');f.tap('#rs');f.tap('#qb');g.wait_for_timeout(1500);g.screenshot(path='tp_6.png');f.tap('#qk .m');g.wait_for_timeout(400);g.screenshot(path='tp_7.png');print(E);b.close()
