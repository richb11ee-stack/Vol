import urllib.request as u,json,os,io,zipfile,csv,gzip,datetime as D,concurrent.futures as cf
H={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1','Origin':'https://richb11ee-stack.github.io'}
def get(x):
    try:
        r=u.urlopen(u.Request(x,headers=H),timeout=25);return r.status,{k.lower():v for k,v in r.headers.items()},r.read()
    except Exception as e:return getattr(e,'code',str(e)[:80]),{},b''
os.makedirs('d/new',exist_ok=True);W='https://raw.githubusercontent.com/0xa3k5/web3icons/main/packages/core/src/svgs/';T='https://raw.githubusercontent.com/trustwallet/assets/master/blockchains/'
C={'PUMP':[W+'tokens/branded/PUMP.svg',W+'tokens/background/PUMP.svg','https://cdn.jsdelivr.net/npm/@web3icons/core/dist/svgs/tokens/branded/PUMP.svg',T+'solana/assets/pumpCmXqMfrsAkQ5r49WcJnRayYRqmXz6ae8H7H9Dfn/logo.png','https://static.okx.com/cdn/oksupport/asset/currency/icon/pump.png','https://cdn.jsdelivr.net/gh/MetaMask/contract-metadata@master/icons/solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp/token:pumpCmXqMfrsAkQ5r49WcJnRayYRqmXz6ae8H7H9Dfn.svg','https://app.hyperliquid.xyz/coins/PUMP.svg'],
'WLD':[W+'tokens/branded/WLD.svg',W+'tokens/background/WLD.svg','https://cdn.jsdelivr.net/npm/@web3icons/core/dist/svgs/tokens/branded/WLD.svg',T+'ethereum/assets/0x163f8C2467924be0ae7B5347228CABF260318753/logo.png','https://static.okx.com/cdn/oksupport/asset/currency/icon/wld.png','https://cdn.jsdelivr.net/npm/simple-icons@16.42.0/icons/worldcoin.svg','https://cdn.jsdelivr.net/npm/simple-icons@16.42.0/icons/world.svg','https://app.hyperliquid.xyz/coins/WLD.svg']}
O=[]
for s,l in C.items():
    for i,x in enumerate(l):
        a,h,b=get(x);O.append([s,i,x,a,len(b),h.get('access-control-allow-origin'),h.get('content-type')])
        if a==200:open(f'd/new/{s}{i}.'+('svg' if x.endswith('svg') else 'png'),'wb').write(b)
for s in('PUMP','WLD'):
    a,h,b=get(f'https://data-api.binance.vision/api/v3/klines?interval=15m&symbol={s}USDT&limit=3');O.append([s,'spot',a,b[:300].decode()])
json.dump(O,open('d/new/o.json','w'),indent=0)
rows=[]
def day(q):
    s,d=q;a,_,b=get(f'https://data.binance.vision/data/futures/um/daily/klines/{s}USDT/5m/{s}USDT-5m-{d}.zip')
    if a!=200:return []
    z=zipfile.ZipFile(io.BytesIO(b));return [[s]+r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r[0].isdigit()]
Q=[(s,(D.date(2026,12,30)-D.timedelta(i)).isoformat()) for s in('PUMP','WLD') for i in range(185)]
with cf.ThreadPoolExecutor(12) as p:
    for r in p.map(day,Q):rows+=r
rows.sort(key=lambda r:(r[0],int(r[1])))
with gzip.open('d/new/5m.csv.gz','wt') as f:csv.writer(f).writerows(rows)
print(len(rows))
