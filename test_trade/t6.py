# 양방향(헤지) 계정: 롱과 숏을 같이 들고 있을 때
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
class HW(World):
    def bpos(w,sym=None):
        out=[]
        for ps in('LONG','SHORT'):
            x=w.b['pos'].get('ZECUSDT:'+ps) or dict(a=0,e=0);out.append(dict(symbol='ZECUSDT',positionSide=ps,positionAmt=str(x['a']),entryPrice=str(x['e']),leverage=str(w.b['lev']),unRealizedProfit=str((w.px-x['e'])*x['a']),positionInitialMargin='1'))
        return out
    def bfill(w,o,p):
        k=o['symbol']+':'+o['positionSide'];x=w.b['pos'].get(k) or dict(a=0.0,e=0.0);n=float(o['origQty'])*(1 if o['side']=='BUY' else -1);opening=(o['positionSide']=='LONG')==(n>0)
        if opening:x['e']=(x['e']*abs(x['a'])+p*abs(n))/(abs(x['a'])+abs(n))
        else:
            if not x['a']:o['status']='EXPIRED';return
            if abs(n)>abs(x['a']):n=-x['a']
            w.b['bal']+=(p-x['e'])*-n
        x['a']=round(x['a']+n,8)
        if x['a']:w.b['pos'][k]=x
        else:w.b['pos'].pop(k,None)
        o.update(status='FILLED',executedQty=str(abs(n)),avgPrice=str(p))
    def bcall(w,m,p):
        B=w.b
        if m=='order.place':
            B['calls'].append((m,dict(p)))
            if 'positionSide' not in p or 'reduceOnly' in p:return dict(status=400,error=dict(code=-4061,msg="Order's position side does not match user's setting."))
            o=dict(symbol=p['symbol'],side=p['side'],type=p['type'],origQty=p['quantity'],executedQty='0',clientOrderId=p['newClientOrderId'],positionSide=p['positionSide'],reduceOnly=False,status='NEW',price='0',avgPrice='0')
            if p['type']=='MARKET':w.bfill(o,w.px)
            else:o['price']=f"{w.px if p['side']=='BUY' else w.px+w.tick:.2f}"
            B['ord'][o['clientOrderId']]=o;return dict(status=200,result=dict(o))
        if m=='algoOrder.place':
            B['calls'].append((m,dict(p)));assert p.get('positionSide') in('LONG','SHORT'),p;B['alg'][p['clientAlgoId']]=dict(p);return dict(status=200,result=dict(clientAlgoId=p['clientAlgoId']))
        return super().bcall(m,p)
    def feed(w,p):
        w.px=round(p,2)
        for o in list(w.b['ord'].values()):
            if o['status']=='NEW' and (w.px+w.tick<=float(o['price']) if o['side']=='BUY' else w.px>=float(o['price'])):w.bfill(o,float(o['price']))
        for s in w.chart:
            try:s.send(json.dumps({'data':{'e':'aggTrade','E':1,'s':'ZECUSDT','p':f'{w.px:.2f}','q':'1','T':int(time.time()*1000)}}))
            except Exception:pass
sv=serve();w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:LONG']=dict(a=1.2,e=p+6);B['pos']['ZECUSDT:SHORT']=dict(a=-.8,e=p-4)
with sync_playwright() as pw:
    b,c,g,E=go(pw,w);cd=c.new_cdp_session(g);R=lambda:g.inner_text('#qk .a').replace('\n',' ');Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''));last=lambda:list(B['ord'].values())[-1]
    def T(k,n=None,wt=1100):Bn(k,n).tap(timeout=4000);g.wait_for_timeout(wt)
    def yof(k,i=0):
        a=g.evaluate("k=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,6)===k)r.push(y);return r}",k);bb=g.locator('#c').bounding_box()
        # 평단 줄이 두 개면 묶음을 나눠서 i번째
        G=[];
        for y in a:
            if G and y-G[-1][-1]<=1:G[-1].append(y)
            else:G.append([y])
        return bb['y']+(G[i][0]+G[i][-1])/2
    def drag(y,dy,x=150,n=14):
        P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x,'y':y}])
        for i in range(1,n+1):P('touchMove',[{'x':x,'y':y+dy*i/n}]);g.wait_for_timeout(16)
        g.wait_for_timeout(200);P('touchEnd',[]);g.wait_for_timeout(400)
    g.screenshot(path='shots/h1.png')
    OK('롱·숏 같이 들고 있어도 버튼이 살아 있음(롱 쪽부터)','롱' in R() and '숏 보기' in R() and Bn('sell',1).is_enabled() and '롱정리' in Bn('sell',1).inner_text() and Bn('half').is_enabled(),(R(),Bn('sell',1).inner_text()))
    T('sell',1);o=last();OK('틱 롱정리 1개: 롱 쪽을 매도로 줄임',o['side']=='SELL' and o['positionSide']=='LONG',o);T('cancel')
    g.tap('#qk .a>span');g.wait_for_timeout(400);OK('윗줄을 누르면 숏 쪽으로 바뀜','숏' in R().split('⇄')[0] and '숏정리' in Bn('buy',1).inner_text() and '숏' in Bn('sell',1).inner_text(),(R(),Bn('buy',1).inner_text()))
    g.screenshot(path='shots/h2.png')
    T('buy',1);o=last();OK('틱 숏정리 1개: 숏 쪽을 매수로 줄임',o['side']=='BUY' and o['positionSide']=='SHORT',o);T('cancel')
    g.tap('#qk [data-m="1"]');a0=B['pos']['ZECUSDT:SHORT']['a'];T('sell',1,1500);OK('시장가 숏 1개 추가는 숏 쪽에만',B['pos']['ZECUSDT:SHORT']['a']<a0 and B['pos']['ZECUSDT:LONG']['a']==1.2,B['pos']);g.tap('#qk [data-m=""]');g.wait_for_timeout(1200)
    # 숏 평단 줄(아래쪽 줄)을 아래로 끌면 숏 익절
    ys=sorted([yof('new',0),yof('new',1)]);drag(ys[1],70);OK('숏 평단 줄을 아래로 끌면 숏 익절 예상 이익','익절' in g.inner_text('#qo .c p') and '+' in g.inner_text('#qo .c p'),g.inner_text('#qo .c'));g.screenshot(path='shots/h3.png');g.tap('#qo [data-y="1"]');g.wait_for_timeout(1300);a=list(B['alg'].values());OK('숏 익절은 숏 쪽에만 걸림(매수, SHORT)',len(a)==1 and a[0]['positionSide']=='SHORT' and a[0]['side']=='BUY' and a[0]['type']=='TAKE_PROFIT_MARKET',a)
    # 보고 있지 않은 롱 평단 줄을 잡으면 롱으로 바뀌면서 끌림
    drag(ys[0],-70);OK('롱 평단 줄을 잡아 위로 끌면 롱 익절로 바뀜','익절' in g.inner_text('#qo .c p') and '롱' in R().split('⇄')[0],(g.inner_text('#qo .c'),R()));g.tap('#qo [data-y="1"]');g.wait_for_timeout(1300);a=list(B['alg'].values());OK('롱 익절은 롱 쪽에(매도, LONG), 숏 익절은 그대로',len(a)==2 and a[1]['positionSide']=='LONG' and a[1]['side']=='SELL',a)
    g.wait_for_timeout(3300);g.screenshot(path='shots/h4.png')
    g.tap('#qk [data-m="1"]');T('close',None,300);T('close',None,1800);OK('시장가 정리는 보고 있는 롱만, 숏은 그대로','ZECUSDT:LONG' not in B['pos'] and 'ZECUSDT:SHORT' in B['pos'],B['pos']);g.wait_for_timeout(1500)
    a=list(B['alg'].values());OK('정리한 롱의 익절만 지워지고 숏 익절은 남음',len(a)==1 and a[0]['positionSide']=='SHORT',a);OK('남은 숏이 그대로 보임','숏' in R() and '숏 보기' not in R(),R())
    OK('오류 없음',not E,E[:4]);b.close()
print('결과',OKN)
