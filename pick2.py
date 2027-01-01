"""앱에 더 넣을 만한 종목 찾기: 바이낸스 선물 전체의 24시간 거래대금(웹소켓), OKX의 종목 분류, 최근 10일 하루봉(data.binance.vision)"""
import json,time,urllib.request,concurrent.futures as cf,asyncio,os,io,zipfile,datetime as D
def get(u,raw=False):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:return r.read() if raw else json.load(r)
        except Exception as e:
            if getattr(e,'code',0)==404:return None
            time.sleep(1+i)
    return None
async def bn():
    import websockets
    out={}
    for u in('wss://fstream.binance.com/market/ws/!ticker@arr','wss://fstream.binance.com/ws/!ticker@arr'):
        try:
            async with websockets.connect(u,max_size=None,open_timeout=15) as w:
                t=time.time()
                while time.time()-t<45:
                    for x in json.loads(await asyncio.wait_for(w.recv(),20)):out[x['s']]=[float(x['q']),float(x['P']),float(x['h']),float(x['l']),float(x['c'])]
            if out:return out
        except Exception as e:print(u,repr(e)[:150])
    return out
B=asyncio.run(bn());print('바이낸스',len(B))
ok=get('https://www.okx.com/api/v5/public/instruments?instType=SWAP') or {}
CAT={x['instId'].split('-')[0]:[x.get('instCategory'),x.get('ruleType'),x.get('instFamily')] for x in ok.get('data',[]) if x['instId'].endswith('-USDT-SWAP')}
U={s[:-4]:v for s,v in B.items() if s.endswith('USDT')}
top=sorted(U,key=lambda s:-U[s][0])[:170]
cand=sorted(set(top)|{s for s in U if CAT.get(s,[None])[0] not in (None,'1')})
print('후보',len(cand))
days=[(D.datetime.utcnow().date()-D.timedelta(i)).isoformat() for i in range(1,15)]
def day(q):
    s,d=q;b=get(f'https://data.binance.vision/data/futures/um/daily/klines/{s}USDT/1d/{s}USDT-1d-{d}.zip',raw=True)
    if not b:return s,d,None
    try:
        z=zipfile.ZipFile(io.BytesIO(b));r=[l.split(',') for l in z.read(z.namelist()[0]).decode().split('\n') if l[:1].isdigit()][0]
        return s,d,[float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[7])]
    except Exception as e:return s,d,None
K={}
with cf.ThreadPoolExecutor(32) as p:
    for s,d,r in p.map(day,[(s,d) for s in cand for d in days]):
        if r:K.setdefault(s,{})[d]=r
os.makedirs('d/pick',exist_ok=True);json.dump({'t':time.time(),'U':U,'CAT':CAT,'K':K},open('d/pick/x.json','w'),separators=(',',':'));print(len(K),sum(len(v) for v in K.values()))
