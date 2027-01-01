"""새 종목 3개(TQQQ, STRK, TAO): 60일 5분봉(되돌림 수치와 알람 횟수 재기), 로고 후보 받기"""
import urllib.request as u,json,os,io,zipfile,csv,gzip,datetime as D,concurrent.futures as cf
H={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1','Origin':'https://richb11ee-stack.github.io'}
def get(x):
    for i in range(3):
        try:
            r=u.urlopen(u.Request(x,headers=H),timeout=25);return r.status,{k.lower():v for k,v in r.headers.items()},r.read()
        except Exception as e:
            a=getattr(e,'code',str(e)[:80])
            if a==404:break
    return a,{},b''
os.makedirs('d/new3',exist_ok=True);os.makedirs('d/m5',exist_ok=True)
W='https://raw.githubusercontent.com/0xa3k5/web3icons/main/packages/core/src/svgs/';J='https://cdn.jsdelivr.net/npm/';K='https://static.okx.com/cdn/oksupport/asset/currency/icon/';G='https://raw.githubusercontent.com/wenjinliuu/global-stock-logos/main/logos/us/'
C={'STRK':[W+'tokens/branded/STRK.svg',W+'tokens/background/STRK.svg',W+'networks/branded/starknet.svg',W+'networks/background/starknet.svg',J+'simple-icons@16.42.0/icons/starknet.svg',J+'cryptocurrency-icons@0.18.1/svg/color/strk.svg',K+'strk.png',J+'@web3icons/core/dist/svgs/tokens/branded/STRK.svg'],
'TAO':[W+'tokens/branded/TAO.svg',W+'tokens/background/TAO.svg',W+'networks/branded/bittensor.svg',W+'networks/background/bittensor.svg',J+'simple-icons@16.42.0/icons/bittensor.svg',J+'cryptocurrency-icons@0.18.1/svg/color/tao.svg',K+'tao.png',J+'@web3icons/core/dist/svgs/tokens/branded/TAO.svg'],
'TQQQ':[G+'TQQQ.svg',G+'QQQ.svg',G+'SOXL.svg',J+'simple-icons@16.42.0/icons/proshares.svg',J+'simple-icons@16.42.0/icons/nasdaq.svg',J+'simple-icons@13.21.0/icons/nasdaq.svg','https://raw.githubusercontent.com/gilbarbara/logos/main/logos/nasdaq.svg','https://raw.githubusercontent.com/MetaMask/contract-metadata/master/icons/eip155:999/hip3:xyz_TQQQ.svg','https://raw.githubusercontent.com/MetaMask/contract-metadata/master/icons/eip155:999/hip3:xyz_QQQ.svg']}
O=[]
for s,l in C.items():
    for i,x in enumerate(l):
        a,h,b=get(x);O.append([s,i,x,a,len(b),h.get('access-control-allow-origin'),h.get('content-type')])
        if a==200:open(f'd/new3/{s}{i}.'+('svg' if x.endswith('svg') else 'png'),'wb').write(b)
json.dump(O,open('d/new3/o.json','w'),indent=0)
def day(q):
    s,d=q;a,_,b=get(f'https://data.binance.vision/data/futures/um/daily/klines/{s}USDT/5m/{s}USDT-5m-{d}.zip')
    if a!=200:return s,[]
    z=zipfile.ZipFile(io.BytesIO(b));return s,[[r[0],r[1],r[2],r[3],r[4],r[7]] for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r[0].isdigit()]
Q=[(s,(D.date(2026,12,30)-D.timedelta(i)).isoformat()) for s in('TQQQ','STRK','TAO') for i in range(60)];R={}
with cf.ThreadPoolExecutor(12) as p:
    for s,r in p.map(day,Q):R.setdefault(s,[]).extend(r)
for s,r in R.items():
    r.sort(key=lambda x:int(x[0]))
    with gzip.open(f'd/m5/{s}.csv.gz','wt') as f:csv.writer(f).writerows(r)
    print(s,len(r))
for x in O:print(x[0],x[1],x[3],x[4],x[5],x[6],x[2][-60:])
