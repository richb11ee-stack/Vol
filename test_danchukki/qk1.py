# 단축키 화면: 연습 모드로 눌러 보며 사진
from hy import *
import hy,sys
EX={'symbols':[{'symbol':s+'USDT','status':'TRADING','quoteAsset':'USDT','quantityPrecision':3,'filters':[{'filterType':'PRICE_FILTER','tickSize':t},{'filterType':'LOT_SIZE','stepSize':q,'minQty':q},{'filterType':'MARKET_LOT_SIZE','stepSize':q,'minQty':q,'maxQty':'1000'},{'filterType':'MIN_NOTIONAL','notional':'5'}]} for s,t,q in(('BTC','0.10','0.001'),('ETH','0.01','0.001'),('ZEC','0.01','0.001'),('HYPE','0.001','0.01'))]}
PX={'ZEC':[float(DD['ZEC','15m'][-1][4]),.01],'BTC':[float(DD['BTC','15m'][-1][4]),.1],'ETH':[float(DD['ETH','15m'][-1][4]),.01],'HYPE':[float(DD['HYPE','15m'][-1][4]),.001]}
old=hy.rt
def rt3(r):
    u=r.request.url;h={'access-control-allow-origin':'*'}
    if 'exchangeInfo' in u:return r.fulfill(json=EX,headers=h)
    if 'bookTicker' in u:
        p,t=PX[u.split('symbol=')[1].split('USDT')[0]];return r.fulfill(json={'bidPrice':f'{p:.3f}','askPrice':f'{p+t:.3f}'},headers=h)
    if '/v1/time' in u:return r.fulfill(json={'serverTime':0},headers=h)
    return old(r)
ant.rt=rt3;hy.rt=rt3
WS=[]
def go(b,vp,url,**k):
    ant.END=E0-400000;c=ctx(b,viewport=vp,service_workers='block',**k);c.route_web_socket('**',lambda ws:WS.append(ws))
    c.add_init_script("""localStorage.btcliq='{"tf":"15m","sym":"ZEC"}';localStorage.bigbb='0'""");g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));g.on('console',lambda m:E.append(m.text) if m.type=='error' and 'trade' in m.text else None);g.goto(U+url);g.wait_for_timeout(2500)
    if 'pc' not in url:g.get_by_text('차트',exact=True).last.click();g.wait_for_timeout(2500)
    return c,g,[f for f in g.frames if 'btc.html' in f.url][0],E
if __name__=='__main__':
  with sync_playwright() as pw:
    b=pw.chromium.launch();c,g,f,E=go(b,{'width':375,'height':812},'index.html',device_scale_factor=3,has_touch=True,is_mobile=True)
    g.screenshot(path='qk_0.png');f.tap('#qb');g.wait_for_timeout(1800);g.screenshot(path='qk_1.png')
    T=lambda k,n:(f.tap(f'#qk [data-k={k}][data-n="{n}"]'),g.wait_for_timeout(1300))
    P=lambda:f.inner_text('#qk').replace('\n','|')
    def feed(p):  # 차트에도 같은 가격이 흐르게
        PX['ZEC'][0]=p
        for w in WS[-1:]:w.send(json.dumps({'data':{'e':'aggTrade','E':1,'s':'ZECUSDT','p':f'{p:.2f}','T':f.evaluate('Date.now()')}}))
    p0=PX['ZEC'][0];print(P());T('buy',1);feed(p0-.6);g.wait_for_timeout(1500);T('buy',1);feed(p0-4);g.wait_for_timeout(1500);T('buy',2);feed(p0-7);g.wait_for_timeout(1500);feed(p0-5);T('buy',2);feed(p0-1.5);g.wait_for_timeout(3000);print(P());g.screenshot(path='qk_2.png');f.tap('#qb');g.wait_for_timeout(900);g.screenshot(path='qk_5.png');f.tap('#qb');g.wait_for_timeout(500)
    f.tap('#qk .m');g.wait_for_timeout(500);g.screenshot(path='qk_3.png');print(E);c.close()
    c,g,f,E=go(b,{'width':1500,'height':860},'index.html?pc');f.click('#qb');g.wait_for_timeout(1800);g.keyboard.press('1');f.locator('#c').click(position={'x':200,'y':150});g.wait_for_timeout(300);f.locator('#c').click(position={'x':200,'y':150});g.keyboard.press('1');g.wait_for_timeout(1300);PX['ZEC'][0]-=1;g.wait_for_timeout(3500);print(P());g.screenshot(path='qk_4.png');print(E);b.close()
