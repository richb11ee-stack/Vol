import urllib.request as u,io,zipfile,csv,concurrent.futures as cf,numpy as np,os,lzma,datetime as D
def get(x):
    for i in range(4):
        try:return u.urlopen(x,timeout=40).read()
        except Exception as e:
            if getattr(e,'code',0)==404:return None
    return None
def mon(q):
    s,m=q;b=get(f'https://data.binance.vision/data/futures/um/monthly/klines/{s}USDT/15m/{s}USDT-15m-{m}.zip')
    if not b:return []
    z=zipfile.ZipFile(io.BytesIO(b));return [[int(r[0])//900000,*map(float,(r[1],r[2],r[3],r[4],r[7]))] for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0].isdigit()]
os.makedirs('d/hist',exist_ok=True);M=lambda a:[f'{y}-{m:02d}' for y in range(a,2027) for m in range(1,13) if (y,m)<(2026,12)]
for s,a in(('BTC',2020),('ETH',2021),('ZEC',2024),('SOL',2024),('XRP',2024),('DOGE',2024),('BNB',2024),('LINK',2024),('NEAR',2024),('HYPE',2025)):
    with cf.ThreadPoolExecutor(12) as p:R=sum(p.map(mon,[(s,m) for m in M(a)]),[])
    R.sort();A=np.array(R);t=A[:,0].astype('i4');P=A[:,1:5].astype('f4');V=A[:,5].astype('f4');b=io.BytesIO();np.savez(b,t=t,P=P,V=V.astype('f2') if 0 else (V/1e3).astype('f4'))
    open(f'd/hist/{s}.xz','wb').write(lzma.compress(b.getvalue(),preset=6));print(s,len(t),os.path.getsize(f'd/hist/{s}.xz'),flush=True)
