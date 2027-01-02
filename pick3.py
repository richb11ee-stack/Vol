"""알트 추천용(2027-01-03): 바이낸스 선물 전체의 24시간 거래대금(웹소켓), 호가 벌어짐(웹소켓), OKX의 종목 분류, 최근 14일 하루봉과 최근 3일 15분봉(data.binance.vision). pick2.py에 15분봉과 호가 벌어짐을 더한 것"""
import json,time,urllib.request,concurrent.futures as cf,asyncio,os,io,zipfile,statistics,datetime as D
def get(u,raw=False):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:return r.read() if raw else json.load(r)
        except Exception as e:
            if getattr(e,'code',0) in(403,404):return None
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
async def book():
    """호가 벌어짐: 25초 동안 모든 종목의 맨 앞 사는 값·파는 값을 받아, 종목마다 (파는 값-사는 값)의 가장 작은 값(=한 틱쯤)과 가운데 값을 냄"""
    import websockets
    S={}
    for u in('wss://fstream.binance.com/public/ws/!bookTicker','wss://fstream.binance.com/market/ws/!bookTicker','wss://fstream.binance.com/ws/!bookTicker'):
        try:
            async with websockets.connect(u,max_size=None,open_timeout=15) as w:
                t=time.time()
                while time.time()-t<25:
                    x=json.loads(await asyncio.wait_for(w.recv(),15))
                    for x in(x if isinstance(x,list) else [x]):
                        if 'b' in x and 'a' in x and 's' in x:
                            b,a=float(x['b']),float(x['a'])
                            if a>b>0:S.setdefault(x['s'],[]).append((a-b,(a+b)/2))
            if len(S)>50:break
        except Exception as e:print(u,repr(e)[:150])
    return {s:[min(d for d,_ in v),statistics.median(d/m*1e4 for d,m in v),v[-1][1],len(v)] for s,v in S.items() if len(v)>=5}
B=asyncio.run(bn());print('바이낸스',len(B))
BK=asyncio.run(book());print('호가',len(BK))
ok=get('https://www.okx.com/api/v5/public/instruments?instType=SWAP') or {}
CAT={x['instId'].split('-')[0]:[x.get('instCategory'),x.get('ruleType'),x.get('instFamily')] for x in ok.get('data',[]) if x['instId'].endswith('-USDT-SWAP')}
U={s[:-4]:v for s,v in B.items() if s.endswith('USDT')}
cand=sorted(U,key=lambda s:-U[s][0])[:220]
print('후보',len(cand))
days=[(D.datetime.utcnow().date()-D.timedelta(i)).isoformat() for i in range(1,15)]
def rows(s,iv,d):
    b=get(f'https://data.binance.vision/data/futures/um/daily/klines/{s}USDT/{iv}/{s}USDT-{iv}-{d}.zip',raw=True)
    if not b:return []
    try:
        z=zipfile.ZipFile(io.BytesIO(b));return [[float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[7])] for r in (l.split(',') for l in z.read(z.namelist()[0]).decode().split('\n') if l[:1].isdigit())]
    except Exception as e:return []
def day(q):
    s,d=q;r=rows(s,'1d',d);return s,d,(r[0] if r else None)
K={}
with cf.ThreadPoolExecutor(32) as p:
    for s,d,r in p.map(day,[(s,d) for s in cand for d in days]):
        if r:K.setdefault(s,{})[d]=r
# 15분봉: 자료실에 올라온 가장 최근 3일
last=sorted({d for v in K.values() for d in v})[-3:]
def m15(s):
    bars=[b for d in last for b in rows(s,'15m',d)]
    if len(bars)<150:return s,None
    rg=[(b[1]-b[2])/b[2]*100 for b in bars if b[2]>0];q=[b[4] for b in bars]
    return s,[round(statistics.median(rg),3),round(statistics.mean(rg),3),round(sum(1 for v in rg if v>=1)/len(rg)*100,1),round(sum(1 for v in rg if v>=2)/len(rg)*100,1),round(statistics.median(q)),len(bars)]
with cf.ThreadPoolExecutor(24) as p:M={s:v for s,v in p.map(m15,cand) if v}
os.makedirs('d/pick3',exist_ok=True);json.dump({'t':time.time(),'last':last,'U':U,'BK':{s[:-4]:v for s,v in BK.items() if s.endswith('USDT')},'CAT':CAT,'K':K,'M':M},open('d/pick3/x.json','w'),separators=(',',':'));print(len(K),sum(len(v) for v in K.values()),len(M),last)
