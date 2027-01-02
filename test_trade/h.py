# 주문 기능 시험 틀. 쓰는 법과 주의할 점은 저장소의 TRADE.md 6번을 보세요. 크롬은 /usr/bin/google-chrome 에 있다고 봅니다
# 시험 틀: 가짜 바이낸스, 가짜 OKX, 차트 시세. 진짜 거래소에는 아무것도 안 감
import json,time,re,threading,http.server,functools,urllib.parse,os,sys
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);os.chdir(HERE);os.makedirs('shots',exist_ok=True);PORT=8123;U=f'http://127.0.0.1:{PORT}/'
def serve():
    h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT);h.log_message=lambda *a:None
    class Q(http.server.SimpleHTTPRequestHandler):
        def __init__(s,*a,**k):super().__init__(*a,directory=ROOT,**k)
        def log_message(s,*a):pass
    http.server.ThreadingHTTPServer.allow_reuse_address=True
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),Q);threading.Thread(target=sv.serve_forever,daemon=True).start();return sv
RAW=[l.strip().split(',') for l in open(os.path.join(HERE,'zec15.csv')) if l.strip()]
def klines():
    now=int(time.time()*1000);slot=now-now%900000;d=slot-int(RAW[-1][0]);return[[int(r[0])+d,r[1],r[2],r[3],r[4],r[5],int(r[6])+d,*r[7:]] for r in RAW[-600:]]
MULT={'BTC':60.6,'ETH':3.1,'HYPE':.031,'NEAR':.0021}
ICODE={'ZEC-USDT-SWAP':234991,'BTC-USDT-SWAP':10459};IDOF={v:k for k,v in ICODE.items()}  # OKX 종목 번호(2027-01-01 진짜 OKX에서 받은 값)
class World:
    """가짜 거래소 두 곳. px: 지금 가격"""
    def __init__(w):
        w.px=float(RAW[-1][4]);w.tick=.01;w.log=[];w.chart=[];w.CORS=True;w.pub=[];w.BBO=True
        # 바이낸스
        w.b=dict(bal=1000.0,lev=20,pos={},ord={},alg={},hedge=False,fail=None,mute=False,calls=[])
        # OKX (ZEC 1계약=0.1개)
        w.o=dict(bal=2000.0,lev=10,pos={},ord={},alg={},hedge=False,fail=None,mute=False,calls=[],socks=[],rest=[],aid=1000)
        # 바이낸스 실시간 알림(user data stream). uds: 되는지(환경 변수 UDS=0이면 처음부터 안 됨 = 예전처럼 주기적으로만 확인), udsform: 받아 주는 주소 모양(both/path/query)
        w.b.update(uds=os.environ.get('UDS','1')!='0',udsform='both');w.uds=[];w.udslog=[];w.udsbad=[];w.LK='L'*40+'k1'
        bf=w.bfill
        def bfill2(o,p):
            s0=o.get('status');bf(o,p)
            if o.get('status')!=s0:w.ufill(o)
        w.bfill=bfill2
    # ---------- 공통 ----------
    def feed(w,p):
        w.px=round(p,2)
        for o in list(w.b['ord'].values()):
            if o['status']=='NEW' and o['type']=='LIMIT' and (w.px+w.tick<=float(o['price']) if o['side']=='BUY' else w.px>=float(o['price'])):w.bfill(o,float(o['price']))
        for a in list(w.b['alg'].values()):
            buy=a['side']=='BUY';t=float(a['triggerPrice']);tp=a['type'][0]=='T'
            if (w.px<=t) if (buy==tp) else (w.px>=t):
                del w.b['alg'][a['clientAlgoId']];x=w.b['pos'].get(a['symbol'])
                if x:w.bfill(dict(symbol=a['symbol'],side=a['side'],origQty=str(abs(x['a'])),reduceOnly=True,status='NEW',type='MARKET'),w.px)
        for o in list(w.o['ord'].values()):
            if o['state']=='live' and o['ordType']!='market' and (w.px+w.tick<=float(o['px']) if o['side']=='buy' else w.px>=float(o['px'])):w.ofill(o,float(o['px']))
        for a in list(w.o['alg'].values()):
            buy=a['side']=='buy';tp='tpTriggerPx' in a;t=float(a.get('tpTriggerPx') or a.get('slTriggerPx'))
            if (w.px<=t) if (buy==tp) else (w.px>=t):
                del w.o['alg'][a['algoId']];x=w.o['pos'].get(a['instId'])
                if x:w.ofill(dict(instId=a['instId'],side=a['side'],sz=str(abs(x['a'])),reduceOnly=True,state='live',ordType='market',clOrdId='',accFillSz='0'),w.px)
                for k in list(w.o['alg']):  # cxlOnClosePos
                    if w.o['alg'][k]['instId']==a['instId']:del w.o['alg'][k]
        for s,i in list(getattr(w,'pub',[])):w.obbo(s,i)
        for s in w.chart:
            try:s.send(json.dumps({'data':{'e':'aggTrade','E':1,'s':'ZECUSDT','p':f'{w.px:.2f}','q':'1','T':int(time.time()*1000)}}))
            except Exception:pass
    # ---------- OKX 공개 호가(bbo-tbt) ----------
    def obbo(w,ws,inst):
        try:ws.send(json.dumps({'arg':{'channel':'bbo-tbt','instId':inst},'data':[{'asks':[[f'{w.px+w.tick:.2f}','1','0','1']],'bids':[[f'{w.px:.2f}','1','0','1']],'ts':str(int(time.time()*1000))}]}))
        except Exception:pass
    def opub(w,ws):
        if not getattr(w,'BBO',True):ws.on_message(lambda m:None);return
        def on(m):
            if m=='ping':return ws.send('pong')
            j=json.loads(m)
            if j.get('op')=='subscribe':
                for a in j['args']:
                    if a['channel']=='bbo-tbt':w.pub.append((ws,a['instId']));w.obbo(ws,a['instId'])
        ws.on_message(on)
    # ---------- 바이낸스 실시간 알림 ----------
    def upush(w,ev):
        ev=dict(ev,E=int(time.time()*1000))
        def send():
            for s,form in list(w.uds):
                try:s.send(json.dumps(dict(stream=w.LK,data=ev) if form=='query' else ev))
                except Exception:
                    try:w.uds.remove((s,form))
                    except ValueError:pass
        send()
    def reap(w):
        while w.udsbad:
            s=w.udsbad.pop()
            try:s.close()
            except Exception:pass
    def ufill(w,o):
        s=o.get('symbol','');w.upush(dict(e='TRADE_LITE',s=s,c=o.get('clientOrderId','')));w.upush(dict(e='ORDER_TRADE_UPDATE',o=dict(s=s,c=o.get('clientOrderId',''),S=o.get('side'),X=o.get('status'),x='TRADE')));w.upush(dict(e='ACCOUNT_UPDATE',a=dict(m='ORDER',P=[dict(s=s)])))
    def udsws(w,ws):
        u=ws.url;form='query' if 'listenKey=' in u else 'path';k=re.search(r'listenKey=([\w-]+)',u) or re.search(r'/private/ws/([\w-]+)$',u)
        ok=bool(w.b.get('uds') and k and k.group(1)==w.LK and w.b.get('udsform','both') in('both',form));w.udslog.append((form,ok))
        if not ok:   # 받아 주지 않는 주소: 끊음. 가로채는 함수 안에서 바로 끊으면 멈추고 다른 스레드에서 끊으면 오류가 나서, 다음 주문 연결 요청을 처리할 때 끊음(reap)
            ws.on_message(lambda m:None);w.udsbad.append(ws);return
        w.uds.append((ws,form));ws.on_message(lambda m:None)
    # ---------- 바이낸스 ----------
    def bfill(w,o,p):
        P=w.b['pos'];x=P.get(o['symbol']) or dict(a=0.0,e=0.0);n=float(o['origQty'])*(1 if o['side']=='BUY' else -1)
        if o.get('reduceOnly') in(True,'true'):
            if not x['a'] or (n>0)==(x['a']>0):o['status']='EXPIRED';return
            if abs(n)>abs(x['a']):n=-x['a']
        if not x['a'] or (n>0)==(x['a']>0):x['e']=(x['e']*abs(x['a'])+p*abs(n))/(abs(x['a'])+abs(n))
        else:w.b['bal']+=(p-x['e'])*-n
        x['a']=round(x['a']+n,8)
        if x['a']:P[o['symbol']]=x
        else:P.pop(o['symbol'],None)
        o.update(status='FILLED',executedQty=str(abs(n)),avgPrice=str(p),updateTime=int(time.time()*1000))
    def bpos(w,sym=None):
        out=[]
        for s in([sym] if sym else list(w.b['pos'])):
            x=w.b['pos'].get(s) or dict(a=0,e=0);out.append(dict(symbol=s,positionSide='BOTH',positionAmt=str(x['a']),entryPrice=str(x['e']),leverage=str(w.b['lev']),unRealizedProfit=str((w.px-x['e'])*x['a']),positionInitialMargin=str(abs(x['a'])*w.px/w.b['lev'])))
        return out
    def bcall(w,m,p):
        B=w.b;B['calls'].append((m,dict(p)))
        E=lambda c,t,s=400:dict(status=s,error=dict(code=c,msg=t))
        if m.startswith('userDataStream.'):   # 실시간 알림 열쇠: 키만 보내야 함(서명이나 다른 값이 섞이면 진짜 바이낸스처럼 거절)
            if set(p)!={'apiKey'}:return E(-1104,'Not all sent parameters were read')
            if not B.get('uds'):return E(-1000,'An unknown error occurred while processing the request.')
            return dict(status=200,result=dict(listenKey=w.LK))
        if 'apiKey' not in p or 'signature' not in p or 'timestamp' not in p:return E(-1102,'param missing')
        if B['fail'] and (B['fail'][0]=='*' or B['fail'][0]==m):
            f=B['fail'];
            if len(f)>3 and f[3]=='once':B['fail']=None
            return E(f[1],f[2])
        R=lambda r:dict(status=200,result=r)
        if m=='v2/account.balance':return R([dict(asset='USDT',balance=str(B['bal']),crossUnPnl=str(sum((w.px*MULT.get(k.split('USDT')[0],1)-x['e'])*x['a'] for k,x in B['pos'].items()))),dict(asset='BNB',balance='0',crossUnPnl='0')])
        if m=='account.position':return R(w.bpos(p['symbol']))
        if m=='v2/account.position':return R(w.bpos())
        if m in('order.status','order.cancel'):
            o=B['ord'].get(p.get('origClientOrderId'))
            if not o:return E(-2013 if m=='order.status' else -2011,'Order does not exist.')
            if m=='order.status' and B.get('late') and time.time()*1000-o.get('time',0)<B['late']*1000:return E(-2013,'Order does not exist.')   # late: 주문 직후 late초 동안은 조회가 "그런 주문 없음"이라고 함(거래소 조회가 주문보다 늦게 따라오는 상황)
            if m=='order.cancel':
                if o['status']!='NEW':return E(-2011,'Unknown order sent.')
                o['status']='CANCELED'
            return R(dict(o))
        if m=='order.place':
            if B['hedge']!=('positionSide' in p):return E(-4061,"Order's position side does not match user's setting.")
            q=float(p['quantity']);
            if q*w.px<5:return E(-4164,"Order's notional must be no smaller than 5")
            if p.get('reduceOnly')=='true':
                x=B['pos'].get(p['symbol'])
                if not x or (x['a']>0)==(p['side']=='BUY'):return E(-2022,'ReduceOnly Order is rejected.')
            elif q*w.px/B['lev']>B['bal']:return E(-2019,'Margin is insufficient.')
            assert re.fullmatch(r'[\.A-Z\:/a-z0-9_-]{1,36}',p['newClientOrderId'])
            o=dict(symbol=p['symbol'],side=p['side'],type=p['type'],origQty=p['quantity'],executedQty='0',clientOrderId=p['newClientOrderId'],positionSide='BOTH',reduceOnly=p.get('reduceOnly')=='true',status='NEW',time=int(time.time()*1000),price='0',avgPrice='0')
            if p['type']=='MARKET':w.bfill(o,w.px+w.tick if p['side']=='BUY' else w.px)
            else:
                assert p.get('timeInForce')=='GTX',p
                if 'price' in p:  # 가격을 정한 지정가(차트의 + 단추). 메이커 전용이라 바로 체결될 가격이면 거절
                    assert 'priceMatch' not in p and getattr(w,'lim',0),p;pr=float(p['price'])
                    if (pr>=w.px+w.tick) if p['side']=='BUY' else (pr<=w.px):return E(-5022,'Due to the order could not be executed as maker, the Post Only order will be rejected.')
                    o['price']=p['price']
                else:
                    assert p.get('priceMatch')=='QUEUE',p
                    o['price']=f"{w.px if p['side']=='BUY' else w.px+w.tick:.2f}"
            B['ord'][o['clientOrderId']]=o;return R(dict(o))
        if m=='algoOrder.place':
            assert p['algoType']=='CONDITIONAL' and p['closePosition']=='true' and p['type'] in('TAKE_PROFIT_MARKET','STOP_MARKET'),p
            t=float(p['triggerPrice']);buy=p['side']=='BUY';tp=p['type'][0]=='T'
            if ((w.px<=t) if (buy==tp) else (w.px>=t)):return E(-2021,'Order would immediately trigger.')
            B['alg'][p['clientAlgoId']]=dict(p);return R(dict(clientAlgoId=p['clientAlgoId'],algoStatus='NEW'))
        if m=='algoOrder.cancel':
            if p['clientAlgoId'] not in B['alg']:return E(-2011,'Unknown order sent.')
            del B['alg'][p['clientAlgoId']];return R(dict(code='200'))
        return E(-1,'unknown method '+m)
    def bws(w,ws):
        w.bs=getattr(w,'bs',[]);w.bs.append(ws)   # 열린 주문 연결들. w.dead에 넣으면 그 연결은 답을 안 함(조용히 죽은 연결)
        def on(msg):
            w.reap()
            if ws in getattr(w,'dead',()):return
            j=json.loads(msg);w.b.setdefault('at',[]).append((time.time(),j['method']))   # 요청이 닿은 시각(빠르기를 잴 때 씀)
            if w.b['mute']:w.b['calls'].append((j['method'],dict(j['params'],_muted=1)));return
            if j['method']=='order.place' and w.b.get('lag'):time.sleep(w.b['lag'])   # 주문 답이 늦게 오는 상황(인터넷 왕복)을 흉내
            if j['method']=='v2/account.position' and w.b.get('plag'):   # 포지션 읽기의 답이 늦게 오는 상황: 물어본 그 순간의 상태를 plag초 뒤에 돌려줌(다른 요청은 안 막음)
                r=w.bcall(j['method'],j['params']);r['id']=j['id'];s_=json.dumps(r);d_=w.b['plag']
                def later():
                    time.sleep(d_)
                    try:ws.send(s_)
                    except Exception:pass
                threading.Thread(target=later,daemon=True).start();return
            def after(r):   # 주문이 걸리거나 취소되면 알림
                m=j['method']
                if r.get('status')==200 and m in('order.place','order.cancel'):
                    o=r['result'];w.upush(dict(e='ORDER_TRADE_UPDATE',o=dict(s=o.get('symbol'),c=o.get('clientOrderId'),S=o.get('side'),X=o.get('status'),x='NEW' if o.get('status')=='NEW' else o.get('status'))))
                elif r.get('status')==200 and m.startswith('algoOrder.'):w.upush(dict(e='ALGO_UPDATE',o=dict(s=j['params'].get('symbol',''))))
            r=w.bcall(j['method'],j['params']);r['id']=j['id'];ws.send(json.dumps(r));after(r)
        ws.on_message(on)
    # ---------- OKX ----------
    def opush(w,ch,data,**k):
        for s in list(w.o['socks']):
            try:s.send(json.dumps(dict(arg=dict(channel=ch),data=data,**k)))
            except Exception:w.o['socks'].remove(s)
    def oposrow(w,inst):
        x=w.o['pos'].get(inst) or dict(a=0,e=0);return dict(instId=inst,posId='p'+inst,posSide='net',pos=str(x['a']),avgPx=str(x['e']),upl=str((w.px-x['e'])*x['a']*.1),lever=str(w.o['lev']),mgnMode='cross',uplRatio='0.01',notionalUsd='1',markPx=str(w.px))
    def oacct(w):return [dict(totalEq=str(w.o['bal']),details=[dict(ccy='USDT',cashBal=str(w.o['bal']),eq=str(w.o['bal']+sum((w.px-x['e'])*x['a']*.1 for x in w.o['pos'].values())))])]
    def ofill(w,o,p):
        P=w.o['pos'];x=P.get(o['instId']) or dict(a=0.0,e=0.0);n=float(o['sz'])*(1 if o['side']=='buy' else -1)
        if o.get('reduceOnly') in(True,'true'):
            if not x['a'] or (n>0)==(x['a']>0):o['state']='canceled';w.opush('orders',[dict(o)]);return
            if abs(n)>abs(x['a']):n=-x['a']
        if not x['a'] or (n>0)==(x['a']>0):x['e']=(x['e']*abs(x['a'])+p*abs(n))/(abs(x['a'])+abs(n))
        else:w.o['bal']+=(p-x['e'])*-n*.1
        x['a']=round(x['a']+n,8)
        if x['a']:P[o['instId']]=x
        else:P.pop(o['instId'],None)
        o.update(state='filled',accFillSz=str(abs(n)),avgPx=str(p))
        w.opush('orders',[dict(o)]);w.opush('positions',[w.oposrow(o['instId'])]);w.opush('account',w.oacct())
    def oop(w,j):
        O=w.o;a=j['args'][0];O['calls'].append((j['op'],dict(a)))
        E=lambda c,m:dict(id=j['id'],op=j['op'],code='1',msg='',data=[dict(clOrdId=a.get('clOrdId',''),ordId='',sCode=c,sMsg=m)])
        if O['fail'] and O['fail'][0] in('*',j['op']):
            f=O['fail']
            if len(f)>3:O['fail']=None
            return E(f[1],f[2])
        if j['op'] in('order','cancel-order'):
            c=a.get('instIdCode')
            if c is None or c=='':return dict(id=j['id'],op=j['op'],code='50014',msg='Parameter instIdCode can not be empty.',data=[])
            if type(c) is not int or 'instId' in a:return dict(id=j['id'],op=j['op'],code='50015',msg='Parameter instIdCode error',data=[])
            if c not in IDOF:return E('51001',"Instrument ID, Instrument ID code, or Spread ID doesn't exist.")
            a=dict(a,instId=IDOF[c])
        if j['op']=='order':
            if O['hedge']!=('posSide' in a):return E('51000','Parameter posSide error')
            assert re.fullmatch(r'[A-Za-z0-9]{1,32}',a['clOrdId']) and a['tdMode']=='cross' and float(a['sz'])==int(float(a['sz'])),a
            if a.get('reduceOnly'):
                x=O['pos'].get(a['instId'])
                if not x or (x['a']>0)==(a['side']=='buy'):return E('51169',"Order failed because you don't have any positions in this direction to reduce")
            elif float(a['sz'])*.1*w.px/O['lev']>O['bal']:return E('51008','Order failed. Insufficient USDT margin in account')
            o=dict(instId=a['instId'],ordId='o'+a['clOrdId'][-6:],clOrdId=a['clOrdId'],side=a['side'],posSide='net',ordType=a['ordType'],px=a.get('px',''),sz=a['sz'],accFillSz='0',avgPx='',state='live',reduceOnly='true' if a.get('reduceOnly') else 'false')
            O['ord'][o['clOrdId']]=o
            def later():
                time.sleep(.15)
                if o['ordType']=='market':w.ofill(o,w.px+w.tick if o['side']=='buy' else w.px)
                else:
                    assert o['ordType']=='post_only',o;f=float(o['px'])
                    if getattr(w,'lim',0):  # 가격을 정한 지정가: 바로 체결될 가격이면 OKX가 취소함
                        if (f>=w.px+w.tick) if o['side']=='buy' else (f<=w.px):o['state']='canceled'
                    else:assert f==(w.px if o['side']=='buy' else round(w.px+w.tick,2)),(o,w.px)
                    w.opush('orders',[dict(o)])
            threading.Thread(target=later,daemon=True).start()
            return dict(id=j['id'],op='order',code='0',msg='',data=[dict(clOrdId=o['clOrdId'],ordId=o['ordId'],sCode='0',sMsg='')])
        if j['op']=='cancel-order':
            o=O['ord'].get(a['clOrdId'])
            if not o:return E('51603','Order does not exist')
            if o['state']!='live':return E('51400','Cancellation failed as the order has been filled, canceled or does not exist')
            o['state']='canceled';w.opush('orders',[dict(o)]);return dict(id=j['id'],op=j['op'],code='0',msg='',data=[dict(clOrdId=o['clOrdId'],ordId=o['ordId'],sCode='0',sMsg='')])
        return E('60012','Illegal request')
    def ows(w,ws):
        def on(msg):
            if msg=='ping':return ws.send('pong')
            j=json.loads(msg)
            if j.get('op')=='login':
                a=j['args'][0];assert a['apiKey'] and a['passphrase'] and a['sign'];return ws.send(json.dumps(dict(event='login',code='0',msg='')))
            if j.get('op')=='subscribe':
                chs=[x['channel'] for x in j['args']]
                for x in j['args']:ws.send(json.dumps(dict(event='subscribe',arg=x)))
                if 'orders' in chs:w.o['socks'].append(ws)   # 주문 쪽 연결
                if 'account' in chs and not w.o.get('quiet'):ws.send(json.dumps(dict(arg=dict(channel='account'),data=w.oacct())))
                if 'positions' in chs and (w.o['pos'] or not w.o.get('quiet')):ws.send(json.dumps(dict(arg=dict(channel='positions'),eventType='snapshot',curPage=1,lastPage=True,data=[w.oposrow(i) for i in w.o['pos']])))
                if 'orders' not in chs:w.o.setdefault('psocks',[]).append(ws)
                return
            if w.o['mute']:w.o['calls'].append((j['op'],dict(j['args'][0],_muted=1)));return
            ws.send(json.dumps(w.oop(j)))
        ws.on_message(on)
    def orest(w,r):
        q=r.request;u=urllib.parse.urlparse(q.url);H={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
        J=lambda d,code='0',msg='':r.fulfill(json=dict(code=code,msg=msg,data=d),headers=H)
        if u.path=='/api/v5/public/time':return J([dict(ts=str(int(time.time()*1000)))])
        if u.path=='/api/v5/public/instruments':
            i=urllib.parse.parse_qs(u.query)['instId'][0]
            w.o['inst']=w.o.get('inst',0)+1
            if w.o.get('nocode')=='down':return r.abort()
            d=dict(instId=i,ctVal='0.1',ctMult='1',lotSz='1',minSz='1',tickSz='0.01',maxMktSz='5000',state='live')
            if w.o.get('nocode')!='none' and i in ICODE:d['instIdCode']=w.o.get('code',{}).get(i,ICODE[i])
            return J([d] if i in ICODE else [])
        if u.path=='/api/v5/market/ticker':return J([dict(bidPx=f'{w.px:.2f}',askPx=f'{w.px+w.tick:.2f}',last=f'{w.px:.2f}')])
        if u.path.startswith('/api/v5/market') or u.path.startswith('/api/v5/public'):return J([])
        # 아래는 서명이 필요한 요청
        if not w.CORS:return r.abort()
        if q.method=='OPTIONS':return r.fulfill(status=204,headers=H)
        h=q.headers;assert h.get('ok-access-key') and h.get('ok-access-sign') and h.get('ok-access-passphrase') and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z',h.get('ok-access-timestamp','')),h
        b=json.loads(q.post_data) if q.post_data else None;w.o['rest'].append((q.method,u.path,b or u.query));O=w.o
        if u.path=='/api/v5/account/balance':return J(w.oacct())
        if u.path=='/api/v5/account/config':return J([dict(posMode='long_short_mode' if O['hedge'] else 'net_mode')])
        if u.path=='/api/v5/account/leverage-info':return J([dict(lever=str(O['lev']),mgnMode='cross')])
        if u.path=='/api/v5/account/set-leverage':O['lev']=int(b['lever']);return J([b])
        if u.path=='/api/v5/trade/order':
            o=O['ord'].get(urllib.parse.parse_qs(u.query)['clOrdId'][0]);return J([dict(o)]) if o else J([],'51603','Order does not exist')
        if u.path=='/api/v5/trade/orders-algo-pending':return J([dict(algoId=k) for k in O['alg']])
        if u.path=='/api/v5/trade/order-algo':
            assert b['ordType']=='conditional' and b['closeFraction']=='1' and b['reduceOnly'] is True and (b.get('tpOrdPx')=='-1' or b.get('slOrdPx')=='-1'),b
            t=float(b.get('tpTriggerPx') or b.get('slTriggerPx'));buy=b['side']=='buy';tp='tpTriggerPx' in b
            if ((w.px<=t) if (buy==tp) else (w.px>=t)):return J([dict(algoId='',sCode='51280',sMsg='SL trigger price must be less than the last price')],'1')
            O['aid']+=1;k=str(O['aid']);O['alg'][k]=dict(b,algoId=k);return J([dict(algoId=k,algoClOrdId=b['algoClOrdId'],sCode='0',sMsg='')])
        if u.path=='/api/v5/trade/cancel-algos':
            k=b[0]['algoId']
            if k not in O['alg']:return J([dict(algoId=k,sCode='51400',sMsg='Cancellation failed')],'1')
            del O['alg'][k];return J([dict(algoId=k,sCode='0',sMsg='')])
        return J([],'50000','unknown '+u.path)
    # ---------- 붙이기 ----------
    def attach(w,c):
        H={'access-control-allow-origin':'*'}
        EX={'symbols':[{'symbol':s+'USDT','status':'TRADING','quoteAsset':'USDT','quantityPrecision':3,'filters':[{'filterType':'PRICE_FILTER','tickSize':t},{'filterType':'LOT_SIZE','stepSize':q,'minQty':q},{'filterType':'MARKET_LOT_SIZE','stepSize':q,'minQty':q,'maxQty':'1000'},{'filterType':'MIN_NOTIONAL','notional':'5'}]} for s,t,q in(('BTC','0.10','0.001'),('ETH','0.01','0.001'),('ZEC','0.01','0.001'),('HYPE','0.001','0.01'))]}
        def fapi(r):
            u=r.request.url
            if 'exchangeInfo' in u:return r.fulfill(json=EX,headers=H)
            if '/v1/time' in u:return r.fulfill(json={'serverTime':int(time.time()*1000)},headers=H)
            if 'klines' in u:
                m=re.search(r'symbol=([A-Z0-9]+)USDT',u);s=m.group(1) if m else ''
                if s=='ZEC' and 'interval=15m' in u:return r.fulfill(json=klines(),headers=H)
                if getattr(w,'multi',False) and s in MULT and 'interval=15m' in u:
                    f=MULT[s];return r.fulfill(json=[[k[0],*[f'{float(x)*f:.4f}' for x in k[1:5]],k[5],k[6],k[7],*k[8:]] for k in klines()],headers=H)
                return r.fulfill(json=[],headers=H)
            if 'ticker/price' in u:return r.fulfill(json=dict(symbol='ZECUSDT',price=str(w.px)),headers=H)
            if 'ticker/24hr' in u:return r.fulfill(json=dict(symbol='ZECUSDT',openPrice=str(w.px*.98),highPrice=str(w.px*1.03),lowPrice=str(w.px*.96),volume='100000',quoteVolume='65000000',lastPrice=str(w.px)),headers=H)
            return r.fulfill(json=[],headers=H)
        c.route('https://fapi.binance.com/**',fapi);c.route('https://www.okx.com/**',w.orest)
        def wsr(ws):
            u=ws.url
            if 'ws-fapi' in u:return w.bws(ws)
            if 'ws.okx.com/ws/v5/private' in u:return w.ows(ws)
            if 'ws.okx.com/ws/v5/public' in u:return w.opub(ws)
            if 'fstream' in u and '/private/' in u:return w.udsws(ws)
            if 'fstream' in u:w.chart.append(ws);ws.on_message(lambda m:None);return
            ws.on_message(lambda m:None)
        c.route_web_socket(re.compile('.*'),wsr)
KEYS="""async()=>{const mk=async(id,k)=>{k.secret=await crypto.subtle.importKey('raw',new TextEncoder().encode('s'.repeat(64)),{name:'HMAC',hash:'SHA-256'},false,['sign']);await new Promise((ok,no)=>{const o=indexedDB.open('pos',1);o.onupgradeneeded=()=>o.result.createObjectStore('k');o.onsuccess=()=>{const t=o.result.transaction('k','readwrite');t.objectStore('k').put(k,id);t.oncomplete=()=>{o.result.close();ok()};t.onerror=no}})};
for(const x of WHO){if(x==='b'){await mk('key',{key:'K'.repeat(64)});localStorage.poson='1'}else{await mk('okx',{key:'okx-key-0000-1111-2222-3333',pass:'pw'});localStorage.posono='1'}}}"""
NETJS="""(()=>{const D=__D__,W=window.WebSocket;if(!D||W.__slow)return;const F=function(url,p){const ws=p?new W(url,p):new W(url);if(!/ws-fapi|fstream\\.binance\\.com\\/private/.test(String(url)))return ws;
const send=ws.send.bind(ws);ws.send=d=>{setTimeout(()=>{try{send(d)}catch(e){}},D)};let h=null;Object.defineProperty(ws,'onmessage',{configurable:true,set(f){h=f},get(){return h}});ws.addEventListener('message',e=>setTimeout(()=>{if(h)h.call(ws,e)},D));return ws};
F.prototype=W.prototype;F.CONNECTING=0;F.OPEN=1;F.CLOSING=2;F.CLOSED=3;F.__slow=1;window.WebSocket=F})()"""
def slow(c,net):
    """인터넷 왕복 시간(초)을 흉내: 바이낸스 주문 연결과 실시간 알림 연결에서 보내는 것과 받는 것을 각각 net/2초씩 늦춤"""
    if net:c.add_init_script(NETJS.replace('__D__',str(net*500)))
def go(pw,w,vp=(375,812),pc=False,who=('b',),ls=None,scale=2,net=0):
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    k=dict(viewport={'width':vp[0],'height':vp[1]},service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul')
    if not pc:k.update(device_scale_factor=scale,has_touch=True,is_mobile=True)
    c=b.new_context(**k);w.attach(c);slow(c,net);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append('PAGEERR '+str(e)));g.on('console',lambda m:E.append(m.text) if m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text else None)
    L=dict(btcliq='{"tf":"15m","sym":"ZEC"}',bigbb='0',tron='1',trok='1');L.update(ls or {})
    g.goto(U+'manifest.json');g.evaluate("([L])=>{for(const k in L)localStorage[k]=L[k]}",[L]);g.evaluate(KEYS.replace('WHO',json.dumps(list(who))))
    g.goto(U+'btc.html'+('?pc' if pc else ''));g.wait_for_timeout(3500);return b,c,g,E
OKN=[0,0]
def OK(n,v,x=''):
    OKN[0 if v else 1]+=1;print('맞음  ' if v else '★안됨 ',n,'' if v else x,flush=True)
