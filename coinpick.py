import json,time,urllib.request,concurrent.futures as cf,asyncio,os
O='https://www.okx.com/api/v5/'
def get(u):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as r:j=json.load(r)
            if j.get('code')=='0':return j['data']
        except Exception as e:err=e
        time.sleep(1+i)
    return []
async def bn():
    import websockets
    out={}
    for u in('wss://fstream.binance.com/market/ws/!ticker@arr','wss://fstream.binance.com/ws/!ticker@arr'):
        try:
            async with websockets.connect(u,max_size=None,open_timeout=15) as w:
                t=time.time()
                while time.time()-t<40:
                    for x in json.loads(await asyncio.wait_for(w.recv(),20)):out[x['s']]=[float(x['q']),float(x['P']),float(x['h']),float(x['l']),float(x['c'])]
            if out:return out
        except Exception as e:print(u,repr(e)[:150])
    return out
B=asyncio.run(bn());print('바이낸스',len(B))
I={x['instId']:x for x in get(O+'public/instruments?instType=SWAP')};T={x['instId']:x for x in get(O+'market/tickers?instType=SWAP')}
L=[]
for k,x in T.items():
    if not k.endswith('-USDT-SWAP'):continue
    i=I.get(k,{});q=float(x['volCcy24h'] or 0)*float(x['last'] or 0);L.append((q,k,i.get('listTime'),i.get('instCategory'),float(x['askPx'] or 0),float(x['bidPx'] or 0)))
L.sort(reverse=True);L=[z for z in L if z[0]>8e6][:90]
def kl(z):
    k=z[1];r=[];a=''
    for _ in range(10):
        d=get(f'{O}market/history-candles?instId={k}&bar=15m&limit=300'+(f'&after={a}' if a else ''))
        if not d:break
        r+=d;a=d[-1][0]
        if len(r)>=2880:break
        time.sleep(.15)
    return k,[[int(c[0])]+[float(v) for v in c[1:5]]+[float(c[7])] for c in r][::-1]
with cf.ThreadPoolExecutor(3) as p:K=dict(p.map(kl,L))
os.makedirs('d/cp',exist_ok=True);json.dump({'t':time.time(),'B':B,'L':L,'K':K},open('d/cp/x.json','w'),separators=(',',':'));print(len(K),{k:len(v) for k,v in list(K.items())[:5]})
