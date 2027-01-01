import urllib.request as u,json,os,struct
H={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1','Origin':'https://richb11ee-stack.github.io'}
def get(x):
    try:
        r=u.urlopen(u.Request(x,headers=H),timeout=25);return r.status,{k.lower():v for k,v in r.headers.items()},r.read()
    except Exception as e:return getattr(e,'code',str(e)[:80]),{},b''
T='https://raw.githubusercontent.com/trustwallet/assets/master/blockchains/';J='https://cdn.jsdelivr.net/'
L=[T+'ethereum/assets/0x77E06c9eCCf2E797fd462A92B6D7642EF85b0A44/logo.png',T+'bittensor/info/logo.png',T+'starknet/info/logo.png','https://app.hyperliquid.xyz/coins/TAO.svg','https://app.hyperliquid.xyz/coins/STRK.svg',
J+'npm/@lobehub/icons-static-svg@1.107.0/icons/bittensor.svg',J+'npm/@lobehub/icons-static-svg@latest/icons/bittensor.svg',J+'gh/spothq/cryptocurrency-icons@master/svg/color/tao.svg',
'https://raw.githubusercontent.com/opentensor/bittensor/master/assets/bittensor.svg','https://raw.githubusercontent.com/ErikThiart/cryptocurrency-icons/master/128/bittensor.png','https://raw.githubusercontent.com/ErikThiart/cryptocurrency-icons/master/svg/bittensor.svg',
J+'npm/@web3icons/core/dist/svgs/networks/background/starknet.svg',J+'npm/@web3icons/core/dist/svgs/networks/branded/starknet.svg','https://static.okx.com/cdn/oksupport/asset/currency/icon/tao20240423.png',
'https://raw.githubusercontent.com/cosmostation/chainlist/master/chain/bittensor/asset/tao.png','https://raw.githubusercontent.com/cosmostation/chainlist/master/chain/bittensor/asset/tao.svg','https://raw.githubusercontent.com/hyperliquid-dex/hyperliquid-assets/main/TAO.svg']
os.makedirs('d/new3',exist_ok=True);O=[]
for i,x in enumerate(L):
    a,h,b=get(x);dim=struct.unpack('>II',b[16:24]) if b[:4]==b'\x89PNG' else None;O.append([i,x,a,len(b),h.get('access-control-allow-origin'),h.get('content-type'),dim])
    if a==200:open(f'd/new3/L{i}.'+('svg' if b.lstrip()[:1]==b'<' else 'png'),'wb').write(b)
json.dump(O,open('d/new3/o2.json','w'),indent=0)
for x in O:print(x)
