"""OKX 종목 번호(instIdCode)가 공개 종목 목록에 어떻게 실려 오는지 확인"""
import json,urllib.request,os,time
def get(u):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:return r.status,dict(r.headers),r.read().decode()
        except Exception as e:
            err=repr(e)[:200];time.sleep(1+i)
    return 0,{},err
S='BTC ETH ZEC HYPE NEAR ENA PUMP WLD QQQ ANT SOXL XAU SNDK NVDA XAG MU KORU SKHYNIX MSTR SPCX INTC AMD ORCL CRCL PLTR RKLB AVGO CRWV NBIS MRVL CBRS USAR CRML GPRO'.split()
O={'one':{},'all':{}}
for s in('PUMP','BTC','NVDA'):
    a,h,b=get(f'https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId={s}-USDT-SWAP');O['one'][s]={'status':a,'cors':h.get('Access-Control-Allow-Origin') or h.get('access-control-allow-origin'),'raw':b[:1800]}
a,h,b=get('https://www.okx.com/api/v5/public/instruments?instType=SWAP')
try:
    d=json.loads(b)['data'];M={x['instId']:x for x in d}
    O['n']=len(d);O['types']=sorted({type(x.get('instIdCode')).__name__ for x in d});O['missing']=sum(1 for x in d if x.get('instIdCode') in(None,''))
    for s in S:
        x=M.get(s+'-USDT-SWAP');O['all'][s]=None if not x else [x.get('instIdCode'),x.get('state'),x.get('instCategory')]
except Exception as e:O['err']=repr(e)[:200]+b[:300]
os.makedirs('d/okx',exist_ok=True);json.dump(O,open('d/okx/code.json','w'),ensure_ascii=False,indent=0);print(json.dumps(O,ensure_ascii=False)[:3000])
